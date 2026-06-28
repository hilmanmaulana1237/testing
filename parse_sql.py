import csv

def parse_sql_insert(sql_content):
    # Find the VALUES part
    idx = sql_content.find("VALUES")
    if idx == -1:
        return []
    values_str = sql_content[idx + 6:].strip()
    if values_str.endswith(';'):
        values_str = values_str[:-1]
        
    tuples = []
    in_string = False
    escape = False
    current_tuple = []
    current_val = ""
    in_tuple = False
    
    for char in values_str:
        if not in_tuple:
            if char == '(':
                in_tuple = True
                current_tuple = []
                current_val = ""
                in_string = False
                escape = False
        else:
            if in_string:
                if escape:
                    current_val += char
                    escape = False
                elif char == '\\':
                    current_val += char
                    escape = True
                elif char == "'":
                    in_string = False
                    current_val += char
                else:
                    current_val += char
            else:
                if char == "'":
                    in_string = True
                    current_val += char
                elif char == ',':
                    current_tuple.append(current_val.strip())
                    current_val = ""
                elif char == ')':
                    current_tuple.append(current_val.strip())
                    tuples.append(current_tuple)
                    in_tuple = False
                else:
                    current_val += char
    return tuples

try:
    with open('d:/Project/sql/event_registrations.sql', 'r', encoding='utf-8') as f:
        content = f.read()

    inserts = []
    # Find all insert statements
    # We can split by "INSERT INTO `event_registrations`"
    parts = content.split("INSERT INTO `event_registrations`")
    for part in parts[1:]:
        # Each part starts with " (...) VALUES (...);"
        # We can extract until the first semicolon
        stmt = part.split(';')[0]
        inserts.append(stmt)
        
    all_records = []
    for ins in inserts:
        all_records.extend(parse_sql_insert("VALUES" + ins.split("VALUES")[1]))

    with open('d:/Project/sql/tentative_participants.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['full_name', 'whatsapp_number', 'normalized_whatsapp_number', 'attendance_status'])
        for record in all_records:
            if len(record) > 9:
                status = record[9].strip("'")
                if status == 'tentative':
                    writer.writerow([record[2].strip("'"), record[5].strip("'"), record[6].strip("'"), status])
    print("CSV created successfully with", len([r for r in all_records if len(r) > 9 and r[9].strip("'") == 'tentative']), "records.")
except Exception as e:
    print("Error:", e)
