from flask import Flask, render_template, send_file, jsonify
import pandas as pd
import os
import subprocess
import sys

app = Flask(__name__)

# Path to your data
DATA_PATH = "data/processed/final_details.csv"

def get_live_data():
    """Reads and cleans the CSV data safely."""
    if os.path.exists(DATA_PATH):
        try:
            df = pd.read_csv(DATA_PATH)
            
            # SAFE PRICE CLEANING LOGIC (Removes currency symbols like £, $, Â)
            if 'price' in df.columns:
                df['price_num'] = pd.to_numeric(
                    df['price'].astype(str).str.replace(r'[^\d.]', '', regex=True),
                    errors='coerce'
                ).fillna(0.0)
            return df
        except Exception as e:
            print(f"Error reading CSV: {e}")
            return pd.DataFrame()
    return pd.DataFrame()

@app.route('/')
def index():
    """Renders the main dashboard page."""
    df = get_live_data()
    
    if not df.empty:
        stats = {
            "total": len(df),
            "avg_price": df['price_num'].mean() if 'price_num' in df.columns else 0,
            "categories": df['category_name'].nunique() if 'category_name' in df.columns else 0
        }
        recent_items = df.tail(5).to_dict('records')
    else:
        stats = {"total": 0, "avg_price": 0, "categories": 0}
        recent_items = []

    return render_template('dashboard.html', stats=stats, recent_items=recent_items)

@app.route('/api/stats')
def api_stats():
    """API endpoint for live JS polling."""
    df = get_live_data()
    if df.empty:
        return jsonify({"total": 0, "labels": [], "values": []})
    
    # Group by category for the chart
    if 'category_name' in df.columns:
        cat_counts = df['category_name'].value_counts().head(5).to_dict()
    else:
        cat_counts = {}

    return jsonify({
        "total": len(df),
        "labels": list(cat_counts.keys()),
        "values": list(cat_counts.values())
    })

@app.route('/download')
def download():
    """Downloads the CSV file."""
    if os.path.exists(DATA_PATH):
        return send_file(DATA_PATH, as_attachment=True)
    return "File not found. Run the harvester first!", 404

@app.route('/start-harvester', methods=['POST'])
def start_harvester():
    """Triggers the scraper as a background process."""
    try:
        # Command: python scripts/harvester.py run_all --site books_toscrape
        command = [sys.executable, "scripts/harvester.py", "run_all", "--site", "books_toscrape"]
        
        # Run in background (non-blocking)
        subprocess.Popen(command)
        
        return jsonify({"status": "success", "message": "Harvester started successfully!"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)