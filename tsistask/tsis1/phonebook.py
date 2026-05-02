import psycopg2
import json
import csv
from psycopg2.extras import DictCursor
from connect import connect

def get_connection():
    return connect()

def print_contacts(cursor):
    rows = cursor.fetchall()
    if not rows:
        print("No records found.")
        return
    for row in rows:
        print(dict(row))

def filter_by_group(conn):
    group_name = input("Enter group name to filter: ")
    with conn.cursor(cursor_factory=DictCursor) as cur:
        cur.execute("""
            SELECT c.name, c.email, g.name as group
            FROM contacts c
            JOIN groups g ON c.group_id = g.id
            WHERE g.name = %s
        """, (group_name,))
        print_contacts(cur)

def search_by_email(conn):
    email_query = input("Enter email snippet to search: ")
    with conn.cursor(cursor_factory=DictCursor) as cur:
        cur.execute("""
            SELECT name, email, birthday 
            FROM contacts 
            WHERE email ILIKE %s
        """, (f"%{email_query}%",))
        print_contacts(cur)

def sort_contacts(conn):
    sort_by = input("Sort by (name / birthday / created_at): ").strip()
    valid_columns = ['name', 'birthday', 'created_at']
    if sort_by not in valid_columns:
        print("Invalid sorting column.")
        return
    
    with conn.cursor(cursor_factory=DictCursor) as cur:
        cur.execute(f"SELECT name, email, birthday, created_at FROM contacts ORDER BY {sort_by} ASC")
        print_contacts(cur)

def pagination_loop(conn):
    limit = 5
    offset = 0
    with conn.cursor(cursor_factory=DictCursor) as cur:
        while True:
            cur.execute("SELECT * FROM get_contacts_paginated(%s, %s)", (limit, offset))
            rows = cur.fetchall()
            
            print(f"\n--- Page {offset//limit + 1} ---")
            if not rows:
                print("No contacts to display on this page.")
            else:
                for row in rows:
                    print(dict(row))
            
            cmd = input("\n[n]ext page, [p]rev page, [q]uit: ").lower()
            if cmd == 'n':
                if len(rows) == limit:
                    offset += limit
                else:
                    print("You are on the last page.")
            elif cmd == 'p':
                offset = max(0, offset - limit)
            elif cmd == 'q':
                break

def export_json(conn):
    with conn.cursor(cursor_factory=DictCursor) as cur:
        cur.execute("""
            SELECT c.name, c.email, c.birthday::TEXT, g.name AS group_name,
            (
                SELECT json_agg(json_build_object('phone', p.phone, 'type', p.type))
                FROM phones p WHERE p.contact_id = c.id
            ) as phones
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
        """)
        records = [dict(row) for row in cur.fetchall()]
        
        with open('contacts.json', 'w', encoding='utf-8') as f:
            json.dump(records, f, indent=4, ensure_ascii=False)
    print("Data exported to contacts.json successfully!")

def import_json(conn):
    try:
        with open('contacts.json', 'r', encoding='utf-8-sig') as f:
            data = json.load(f)
    except FileNotFoundError:
        print("contacts.json not found.")
        return

    with conn.cursor() as cur:
        for contact in data:
            name = contact.get('name')
            email = contact.get('email')
            birthday = contact.get('birthday')
            group_name = contact.get('group_name')
            phones = contact.get('phones') or []

            cur.execute("SELECT id FROM contacts WHERE name = %s", (name,))
            res = cur.fetchone()
            
            contact_id = None
            if res:
                action = input(f"Contact '{name}' exists. [s]kip or [o]verwrite? ").lower()
                if action == 's':
                    continue
                else:
                    contact_id = res[0]
                    cur.execute("""
                        UPDATE contacts SET email = %s, birthday = %s WHERE id = %s
                    """, (email, birthday, contact_id))
                    cur.execute("DELETE FROM phones WHERE contact_id = %s", (contact_id,))
            else:
                cur.execute("""
                    INSERT INTO contacts (name, email, birthday) 
                    VALUES (%s, %s, %s) RETURNING id
                """, (name, email, birthday))
                contact_id = cur.fetchone()[0]

            if group_name:
                cur.execute("CALL move_to_group(%s, %s)", (name, group_name))

            for ph in phones:
                if ph and ph.get('phone'):
                    cur.execute("CALL add_phone(%s, %s, %s)", (name, ph.get('phone'), ph.get('type', 'mobile')))
        conn.commit()
    print("JSON Import completed.")

def import_csv(conn):
    try:
        with open('contacts.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            with conn.cursor() as cur:
                for row in reader:
                    try:
                        cur.execute("""
                            INSERT INTO contacts (name, email, birthday) 
                            VALUES (%s, %s, %s) ON CONFLICT (name) DO NOTHING
                        """, (row['name'], row.get('email'), row.get('birthday')))
                        
                        if row.get('group_name'):
                            cur.execute("CALL move_to_group(%s, %s)", (row['name'], row['group_name']))
                        
                        if row.get('phone'):
                            cur.execute("CALL add_phone(%s, %s, %s)", 
                                        (row['name'], row['phone'], row.get('phone_type', 'mobile')))
                    except Exception as e:
                        print(f"Error importing {row['name']}: {e}")
                        conn.rollback()
                        continue
                conn.commit()
        print("CSV Import completed.")
    except FileNotFoundError:
        print("contacts.csv not found.")

def execute_procedures(conn):
    cmd = input("1. Add Phone\n2. Move to Group\n3. Global Search\nSelect option: ")
    with conn.cursor(cursor_factory=DictCursor) as cur:
        if cmd == '1':
            name = input("Contact Name: ")
            phone = input("Phone: ")
            ptype = input("Type (home/work/mobile): ")
            cur.execute("CALL add_phone(%s, %s, %s)", (name, phone, ptype))
            conn.commit()
            print("Phone added.")
        elif cmd == '2':
            name = input("Contact Name: ")
            group = input("Group Name: ")
            cur.execute("CALL move_to_group(%s, %s)", (name, group))
            conn.commit()
            print("Moved to group.")
        elif cmd == '3':
            query = input("Search query: ")
            cur.execute("SELECT * FROM search_contacts(%s)", (query,))
            print_contacts(cur)

def main():
    conn = get_connection()
    if not conn:
        return

    while True:
        print("\n--- Phonebook Menu ---")
        print("1. Filter by Group")
        print("2. Search by Email")
        print("3. Sort Contacts")
        print("4. Paginated View")
        print("5. Export to JSON")
        print("6. Import from JSON")
        print("7. Import from CSV")
        print("8. Execute Stored Procedures")
        print("0. Exit")
        
        choice = input("Select an option: ")
        
        try:
            if choice == '1': filter_by_group(conn)
            elif choice == '2': search_by_email(conn)
            elif choice == '3': sort_contacts(conn)
            elif choice == '4': pagination_loop(conn)
            elif choice == '5': export_json(conn)
            elif choice == '6': import_json(conn)
            elif choice == '7': import_csv(conn)
            elif choice == '8': execute_procedures(conn)
            elif choice == '0':
                conn.close()
                print("Goodbye!")
                break
        except Exception as e:
            print(f"An error occurred: {e}")
            conn.rollback()

if __name__ == '__main__':
    main()