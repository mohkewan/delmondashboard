#!/usr/bin/env python3
"""
Test real database connection to SQL Server
"""
import pyodbc
import sys

def test_database_connection():
    """Test connection to real SQL Server database"""
    
    # Database connection parameters
    server = "46.151.214.96"
    database = "DelmonTeam"
    username = "chatgptuser"
    password = "gptuser@1517@"
    
    print("🔍 Testing database connection...")
    print(f"Server: {server}")
    print(f"Database: {database}")
    print(f"Username: {username}")
    print("=" * 50)
    
    try:
        # Try different connection strings
        connection_strings = [
            f"DRIVER={{FreeTDS}};SERVER={server};DATABASE={database};UID={username};PWD={password};TDS_Version=8.0;",
            f"DRIVER={{FreeTDS}};SERVER={server};PORT=1433;DATABASE={database};UID={username};PWD={password};TDS_Version=8.0;",
            f"DRIVER={{FreeTDS}};SERVER={server};DATABASE={database};UID={username};PWD={password};TDS_Version=7.4;",
            f"DRIVER={{FreeTDS}};SERVER={server};PORT=1433;DATABASE={database};UID={username};PWD={password};TDS_Version=7.4;",
        ]
        
        for i, conn_str in enumerate(connection_strings, 1):
            print(f"\n🔄 Attempt {i}: Testing connection string...")
            print(f"Connection: {conn_str.replace(password, '***')}")
            
            try:
                conn = pyodbc.connect(conn_str, timeout=10)
                print("✅ Connection successful!")
                
                # Test query
                cursor = conn.cursor()
                cursor.execute("SELECT @@VERSION")
                version = cursor.fetchone()
                print(f"📊 SQL Server Version: {version[0]}")
                
                # Get database name
                cursor.execute("SELECT DB_NAME()")
                db_name = cursor.fetchone()
                print(f"🗃️ Connected to database: {db_name[0]}")
                
                # List tables
                cursor.execute("""
                    SELECT TABLE_SCHEMA, TABLE_NAME, TABLE_TYPE 
                    FROM INFORMATION_SCHEMA.TABLES 
                    WHERE TABLE_TYPE = 'BASE TABLE'
                    ORDER BY TABLE_SCHEMA, TABLE_NAME
                """)
                
                tables = cursor.fetchall()
                print(f"\n📋 Found {len(tables)} tables:")
                print("-" * 40)
                for table in tables:
                    print(f"  {table.TABLE_SCHEMA}.{table.TABLE_NAME}")
                
                # Test a simple query on first table if any
                if tables:
                    first_table = f"{tables[0].TABLE_SCHEMA}.{tables[0].TABLE_NAME}"
                    print(f"\n🔍 Testing query on {first_table}:")
                    cursor.execute(f"SELECT TOP 5 * FROM {first_table}")
                    columns = [column[0] for column in cursor.description]
                    rows = cursor.fetchall()
                    
                    print(f"Columns: {', '.join(columns)}")
                    print(f"Sample rows: {len(rows)}")
                    for row in rows:
                        print(f"  {row}")
                
                conn.close()
                print("\n🎉 Database connection test completed successfully!")
                return True
                
            except pyodbc.Error as e:
                print(f"❌ Connection failed: {e}")
                continue
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                continue
        
        print("\n💥 All connection attempts failed!")
        return False
        
    except Exception as e:
        print(f"💥 Fatal error: {e}")
        return False

if __name__ == "__main__":
    success = test_database_connection()
    sys.exit(0 if success else 1)