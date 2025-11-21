from fastapi import APIRouter, UploadFile, File, HTTPException
import polars as pl
import io
from .bank_engine import BankReconciler

router = APIRouter()
reconciler = BankReconciler()

@router.post("/scan-bank-statement")
async def scan_bank_statement(file: UploadFile = File(...)):
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(status_code=400, detail="Invalid file format. Please upload Excel or CSV.")

    content = await file.read()
    
    try:
        if file.filename.endswith('.csv'):
            df = pl.read_csv(io.BytesIO(content))
        else:
            df = pl.read_excel(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")

    # Normalize column names (basic check)
    # We expect 'Narration' or 'Description'
    narration_col = None
    for col in df.columns:
        if col.lower() in ['narration', 'description', 'particulars']:
            narration_col = col
            break
    
    if not narration_col:
        raise HTTPException(status_code=400, detail="Could not find Narration/Description column.")

    # Extract unique narrations
    unique_narrations = df[narration_col].unique().to_list()
    
    # Process in chunks of 50
    chunk_size = 50
    all_classifications = []
    
    for i in range(0, len(unique_narrations), chunk_size):
        batch = unique_narrations[i:i+chunk_size]
        # Filter out non-string or empty
        batch = [str(n) for n in batch if n]
        if batch:
            results = reconciler.classify_batch(batch)
            all_classifications.extend(results)

    # Create a mapping dataframe
    # results is list of dicts: {'narration': str, 'ledger': str, 'confidence': float}
    mapping_df = pl.DataFrame(all_classifications)
    
    # Join back to original dataframe
    # We need to handle the case where mapping_df might be empty or have different types
    if mapping_df.is_empty():
         result_df = df.with_columns([
             pl.lit("Suspense A/c").alias("suggested_ledger"),
             pl.lit("red").alias("status_color"),
             pl.lit(0.0).alias("confidence_score")
         ])
    else:
        # Rename 'narration' in mapping_df to match original column for join
        mapping_df = mapping_df.rename({"narration": narration_col})
        
        # Join
        result_df = df.join(mapping_df, on=narration_col, how="left")
        
        # Fill nulls for unmapped items
        result_df = result_df.with_columns([
            pl.col("ledger").fill_null("Suspense A/c").alias("suggested_ledger"),
            pl.col("confidence").fill_null(0.0).alias("confidence_score")
        ])

        # Add Traffic Light Logic
        # Green > 0.90, Yellow 0.50-0.89, Red < 0.50
        result_df = result_df.with_columns(
            pl.when(pl.col("confidence_score") > 0.90).then(pl.lit("green"))
            .when(pl.col("confidence_score") >= 0.50).then(pl.lit("yellow"))
            .otherwise(pl.lit("red"))
            .alias("status_color")
        )

    # Convert to JSON-serializable format
    return result_df.to_dicts()
