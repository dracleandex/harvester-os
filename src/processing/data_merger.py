import pandas as pd
from loguru import logger

class DataMerger:
    @staticmethod
    def merge_levels(listing_file, detail_file, output_file):
        """Combines listing data and detail data into one master record."""
        try:
            df_listing = pd.read_csv(listing_file)
            df_detail = pd.read_csv(detail_file)
            
            # Merging on 'item_url' or 'item_name' to ensure perfect alignment
            # Using 'item_name' here as it's common to both
            merged_df = pd.merge(df_listing, df_detail, on="item_name", suffixes=('', '_detail'))
            
            # Clean up duplicate columns if necessary
            if 'url' in merged_df.columns and 'item_url' in merged_df.columns:
                merged_df = merged_df.drop(columns=['url'])

            merged_df.to_csv(output_file, index=False)
            logger.success(f"🔗 Master Dataset Created: {len(merged_df)} rows at {output_file}")
            return merged_df
        except Exception as e:
            logger.error(f"❌ Merge failed: {e}")