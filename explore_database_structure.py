#!/usr/bin/env python3
"""
Explore database structure and key tables for financial analysis
"""
import pyodbc
import json
from datetime import datetime

def explore_database_structure():
    """Explore key tables for financial and administrative analysis"""
    
    # Connection parameters
    server = "46.151.214.96"
    database = "DelmonTeam"
    username = "chatgptuser"
    password = "gptuser@1517@"
    
    # Use working connection string from test
    conn_str = f"DRIVER={{FreeTDS}};SERVER={server};PORT=1433;DATABASE={database};UID={username};PWD={password};TDS_Version=8.0;"
    
    try:
        print("🔍 Exploring DelmonTeam database structure...")
        conn = pyodbc.connect(conn_str, timeout=30)
        cursor = conn.cursor()
        
        # Key table categories for financial/administrative analysis
        key_tables = [
            'Employees', 'Company', 'Department', 'Customers', 'Invoice', 
            'PaymentVoucher', 'ReceiptVoucher', 'Attendance', 'SalaryMonthly',
            'Project', 'Orders', 'Fund', 'Bank', 'Currency', 'AccountRecord',
            'Transactions', 'FinancialDue', 'DelmonAccount', 'CostCenter'
        ]
        
        database_info = {
            'connection_successful': True,
            'exploration_date': datetime.now().isoformat(),
            'total_tables': 0,
            'key_tables': {},
            'all_tables': []
        }
        
        # Get all tables
        cursor.execute("""
            SELECT TABLE_SCHEMA, TABLE_NAME, TABLE_TYPE 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_NAME
        """)
        
        all_tables = cursor.fetchall()
        database_info['total_tables'] = len(all_tables)
        database_info['all_tables'] = [f"{t.TABLE_SCHEMA}.{t.TABLE_NAME}" for t in all_tables]
        
        print(f"📊 Total tables found: {len(all_tables)}")
        print("\n🔍 Exploring key business tables...")
        
        for table_name in key_tables:
            try:
                print(f"\n📋 Analyzing table: {table_name}")
                
                # Check if table exists
                cursor.execute(f"""
                    SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES 
                    WHERE TABLE_NAME = '{table_name}'
                """)
                
                if cursor.fetchone()[0] == 0:
                    print(f"   ⚠️  Table {table_name} not found")
                    continue
                
                # Get table structure
                cursor.execute(f"""
                    SELECT 
                        COLUMN_NAME, 
                        DATA_TYPE, 
                        IS_NULLABLE,
                        COLUMN_DEFAULT,
                        CHARACTER_MAXIMUM_LENGTH
                    FROM INFORMATION_SCHEMA.COLUMNS 
                    WHERE TABLE_NAME = '{table_name}'
                    ORDER BY ORDINAL_POSITION
                """)
                
                columns = cursor.fetchall()
                
                # Get record count
                cursor.execute(f"SELECT COUNT(*) FROM dbo.{table_name}")
                record_count = cursor.fetchone()[0]
                
                # Get sample data (first 3 rows)
                cursor.execute(f"SELECT TOP 3 * FROM dbo.{table_name}")
                sample_data = cursor.fetchall()
                column_names = [desc[0] for desc in cursor.description]
                
                table_info = {
                    'exists': True,
                    'record_count': record_count,
                    'columns': [
                        {
                            'name': col.COLUMN_NAME,
                            'type': col.DATA_TYPE,
                            'nullable': col.IS_NULLABLE == 'YES',
                            'max_length': col.CHARACTER_MAXIMUM_LENGTH
                        } for col in columns
                    ],
                    'sample_data': [
                        dict(zip(column_names, [str(val) if val is not None else None for val in row]))
                        for row in sample_data
                    ]
                }
                
                database_info['key_tables'][table_name] = table_info
                
                print(f"   ✅ Records: {record_count:,}")
                print(f"   📄 Columns: {len(columns)}")
                print(f"   🔍 Key columns: {', '.join([col.COLUMN_NAME for col in columns[:5]])}")
                
                if record_count > 0:
                    print(f"   📋 Sample data available: {len(sample_data)} rows")
                
            except Exception as e:
                print(f"   ❌ Error analyzing {table_name}: {e}")
                database_info['key_tables'][table_name] = {
                    'exists': False,
                    'error': str(e)
                }
        
        # Look for financial summary tables
        print(f"\n💰 Looking for financial/accounting tables...")
        financial_keywords = ['account', 'financial', 'payment', 'receipt', 'salary', 'invoice', 'transaction']
        
        financial_tables = []
        for table in all_tables:
            table_name = table.TABLE_NAME.lower()
            if any(keyword in table_name for keyword in financial_keywords):
                financial_tables.append(table.TABLE_NAME)
        
        print(f"📈 Found {len(financial_tables)} financial tables:")
        for ft in financial_tables[:10]:  # Show first 10
            print(f"   • {ft}")
        
        # Save exploration results
        with open('/home/user/webapp/database_structure.json', 'w', encoding='utf-8') as f:
            json.dump(database_info, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Database structure saved to database_structure.json")
        print(f"\n🎉 Database exploration completed successfully!")
        
        # Generate summary for AI assistant
        summary = f"""
DelmonTeam Database Analysis Summary:
=====================================
• Database: SQL Server 2019 on {server}
• Total Tables: {len(all_tables)}
• Key Business Tables Analyzed: {len([t for t in database_info['key_tables'] if database_info['key_tables'][t].get('exists')])}

Key Tables with Data:
"""
        
        for table_name, info in database_info['key_tables'].items():
            if info.get('exists') and info.get('record_count', 0) > 0:
                summary += f"• {table_name}: {info['record_count']:,} records\n"
        
        print(summary)
        
        conn.close()
        return database_info
        
    except Exception as e:
        print(f"💥 Database exploration failed: {e}")
        return None

if __name__ == "__main__":
    result = explore_database_structure()