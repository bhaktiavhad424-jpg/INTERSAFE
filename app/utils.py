def clean_name(x):
    return ' '.join(str(x).strip().lower().split())
def clean_cin(x):
    return str(x).strip().upper()
def is_valid_cin(cin):
    c=clean_cin(cin)
    return len(c)==21 and c[0]=='U'
