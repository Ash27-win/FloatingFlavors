
from app.db.db_loader import get_connection

try:
    conn = get_connection()
    cur = conn.cursor()
    
    required_columns = ['image_url', 'category', 'id', 'price', 'description']
    missing_columns = []
    
    print("Checking columns in 'menu_items'...")
    for col in required_columns:
        cur.execute(f"SHOW COLUMNS FROM menu_items LIKE '{col}'")
        if cur.fetchone():
            print(f"✅ Found column: {col}")
        else:
            print(f"❌ MISSING column: {col}")
            missing_columns.append(col)
            
    cur.close()
    conn.close()
    
    if missing_columns:
        print(f"\nCRITICAL: The following columns are missing: {missing_columns}")
        print("You may need to run an ALTER TABLE command.")
    else:
        print("\nAll required columns are present.")
        
except Exception as e:
    print(f"Error: {e}")
