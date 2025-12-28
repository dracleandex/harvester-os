import pandas as pd
from datetime import datetime
import os

class ReportGenerator:
    @staticmethod
    def generate_html(input_csv, output_html):
        """Generates a full-width HTML report with all scraped data."""
        if not os.path.exists(input_csv):
            return
            
        df = pd.read_csv(input_csv)
        
        # Calculate some quick stats for the header
        total_items = len(df)
        categories = df['category_name'].nunique() if 'category_name' in df.columns else "N/A"
        
        # Basic CSS to make the table readable
        style = """
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background-color: #f4f7f6; }
            h1 { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
            .stats-box { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); margin-bottom: 30px; display: inline-block; min-width: 300px; }
            table { border-collapse: collapse; width: 100%; background: white; box-shadow: 0 2px 5px rgba(0,0,0,0.1); border-radius: 8px; overflow: hidden; }
            th { background-color: #3498db; color: white; text-align: left; padding: 12px; }
            td { padding: 12px; border-bottom: 1px solid #ddd; font-size: 14px; }
            tr:hover { background-color: #f1f1f1; }
            .url-link { color: #3498db; text-decoration: none; font-size: 12px; }
        </style>
        """
        
        # Generate the HTML structure
        # NOTE: Removed .head(10) to show the full dataset
        table_html = df.to_html(index=False, classes='report-table', render_links=True)
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Harvester Export Report</title>
            {style}
        </head>
        <body>
            <h1>🚀 Harvester Export Report</h1>
            <div class="stats-box">
                <p><strong>Total Items Scraped:</strong> {total_items}</p>
                <p><strong>Categories Covered:</strong> {categories}</p>
                <p><strong>Report Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Source File:</strong> {os.path.basename(input_csv)}</p>
            </div>
            
            <h3>📋 Data Table</h3>
            {table_html}
        </body>
        </html>
        """
        
        with open(output_html, "w", encoding="utf-8") as f:
            f.write(html_content)