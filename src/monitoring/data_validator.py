import re

class DataValidator:
    @staticmethod
    def validate_book(book_data):
        issues = []
        
        # 1. Check for missing data
        if not book_data.get('upc'): issues.append("Missing UPC")
        
        # 2. Check Price Format (Should have digits)
        price = str(book_data.get('price_incl_tax', ''))
        if not re.search(r'\d', price):
            issues.append("Invalid Price Format")
            
        # 3. Check Description Length
        if len(book_data.get('full_description', '')) < 20:
            issues.append("Description too short")
            
        return {
            "is_valid": len(issues) == 0,
            "issues": issues,
            "quality_score": max(0, 100 - (len(issues) * 20))
        }