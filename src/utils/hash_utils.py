import hashlib

def generate_url_hash(url):
    return hashlib.sha256(url.encode('utf-8')).hexdigest()