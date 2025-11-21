import mysql.connector
from datetime import date
# from getpass import getpass # To hide password input

# Global variables to store credentials after login
CURRENT_USER = None
CURRENT_PASSWORD = None

def get_db_connection():
    """Establishes and returns a database connection using the globally set credentials."""
    if not CURRENT_USER or not CURRENT_PASSWORD:
        print("Error: No user is logged in.")
        return None
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user=CURRENT_USER,
            password=CURRENT_PASSWORD,
            database="Club_Management_System",
            auth_plugin='mysql_native_password'
        )
        return conn
    except mysql.connector.Error as err:
        print(f"Error: Could not connect to the database. {err}")
        return None

# =g============================================================================
# Helper Function for printing
# =============================================================================
def print_query_results(rows, description):
    """
    Helper function to print query results with human-readable dates/times.
    Addresses request #5.
    """
    if not rows:
        print("No records found.")
        return
        
    print(", ".join([i[0] for i in description]))
    for row in rows:
        # Convert date/time objects to clean strings for printing
        formatted_row = []
        for item in row:
            if isinstance(item, date):
                formatted_row.append(item.isoformat())
            else:
                formatted_row.append(item)
        # Print as a tuple to maintain the row format
        print(tuple(formatted_row))


# ==============================================================================
# VIEW (Read) Operations
# ==============================================================================

def view_table(table_name):
    """
    Generic function to view records from a specified table.
    Includes special handling for MEMBER, CORE_HEADS, and EVENT.
    """
    conn = get_db_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    try:
        if table_name == 'MEMBER':
            print("\n--- Displaying Members with their Club(s) ---")
            # This query joins multiple tables to get human-readable names
            query = """
            SELECT 
                m.SRN,
                m.F_Name,
                m.L_Name,
                m.Email,
                m.Ph_No,
                m.Dept,
                m.Sem,
                m.Designation,
                GROUP_CONCAT(c.Name SEPARATOR ', ') AS Clubs
            FROM MEMBER m
            LEFT JOIN JOINS_CLUB jc ON m.SRN = jc.SRN
            LEFT JOIN CLUB c ON jc.Club_ID = c.Club_ID
            GROUP BY m.SRN
            ORDER BY m.SRN;
            """
            cursor.execute(query)
        
        elif table_name == 'CORE_HEADS':
            print("\n--- Displaying Core Heads with Club and Member Names ---")
            # This query joins multiple tables to get human-readable names
            query = """
            SELECT 
                ch.Core_ID,
                c.Name AS Club_Name,
                co.Active_Year,
                ch.SRN,
                m.F_Name,
                m.L_Name,
                ch.Role
            FROM CORE_HEADS ch
            JOIN CORE co ON ch.Core_ID = co.Core_ID
            JOIN CLUB c ON co.Club_ID = c.Club_ID
            JOIN MEMBER m ON ch.SRN = m.SRN
            ORDER BY c.Name, ch.Role;
            """
            cursor.execute(query)

        elif table_name == 'EVENT':
            # Fix for request #5: Format date and time
            print(f"\n--- Displaying data from {table_name} ---")
            query = """
            SELECT 
                Event_ID, 
                Name, 
                DATE_FORMAT(Date, '%Y-%m-%d') AS Date, 
                TIME_FORMAT(Time, '%H:%i') AS Time, 
                Location, 
                Description, 
                Turnout, 
                Status, 
                Club_ID 
            FROM EVENT
            """
            cursor.execute(query)
            
        else:
            # Original generic logic for all other tables
            valid_tables = [
                'CLUB', 'MENTOR', 'JOINS_CLUB', 'CORE', 
                'MEMBER_ACTIVE_YEARS', 'CLUB_MERCH', 'DELETED_MEMBERS_LOG'
            ]
            if table_name not in valid_tables:
                print(f"Error: Invalid table name '{table_name}'.")
                return
            
            print(f"\n--- Displaying data from {table_name} ---")
            cursor.execute(f"SELECT * FROM {table_name}")
        
        rows = cursor.fetchall()
        # Use the helper function to print results correctly
        print_query_results(rows, cursor.description)

    except mysql.connector.Error as err:
        print(f"Error fetching data from {table_name}: {err}")
    finally:
        cursor.close()
        conn.close()


# ==============================================================================
# CREATE Operations
# ==============================================================================

def add_member_and_join_club():
    """Adds a new member, with real-time validation for each field."""
    def get_non_empty_input(prompt):
        while True:
            user_input = input(prompt).strip()
            if user_input: return user_input
            else: print("Input cannot be empty. Please try again.")

    def get_validated_semester(prompt):
        while True:
            try:
                sem = int(input(prompt))
                if 1 <= sem <= 8: return sem
                else: print("Invalid input. Semester must be a number between 1 and 8.")
            except ValueError:
                print("Invalid input. Please enter a whole number.")

    def get_validated_section(prompt):
        while True:
            section = input(prompt).strip().upper()
            if len(section) == 1 and section.isalpha(): return section
            else: print("Invalid input. Section must be a single letter.")

    def get_validated_date(prompt):
        # Fix for request #1: Add today's date as a default
        today_str = date.today().isoformat()
        while True:
            date_str = input(f"{prompt} (YYYY-MM-DD) [Default: {today_str}]: ").strip()
            if not date_str:
                return today_str  # Use default if input is empty
            try:
                # Validate the format if user provided one
                return date.fromisoformat(date_str)
            except ValueError:
                print("Invalid date format. Please use YYYY-MM-DD.")

    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- Add New Member and Enroll in Club (Procedure) ---")
        p_SRN = get_non_empty_input("Enter SRN (e.g., PES2UG23CS001): ").upper()

        cursor.execute("SELECT F_Name, L_Name FROM MEMBER WHERE SRN = %s", (p_SRN,))
        if cursor.fetchone():
            print(f"\nError: A member with SRN '{p_SRN}' already exists. Aborting.")
            return

        p_F_Name = get_non_empty_input("Enter First Name: ")
        p_L_Name = get_non_empty_input("Enter Last Name: ")
        p_Email = get_non_empty_input("Enter Email: ")
        p_Ph_No = get_non_empty_input("Enter Phone Number: ")
        p_Dept = get_non_empty_input("Enter Department: ")
        p_Sem = get_validated_semester("Enter Semester (1-8): ")
        p_Section = get_validated_section("Enter Section: ")
        p_Club_ID = get_non_empty_input("Enter Club ID to join (e.g., C001): ").upper()
        p_Join_Date = get_validated_date("Enter Join Date")

        args = [p_SRN, p_F_Name, p_L_Name, p_Email, p_Ph_No, p_Dept, p_Sem, p_Section, p_Club_ID, p_Join_Date]
        
        # Call the procedure
        cursor.callproc('EnrollNewMember', args)
        
        # Fetch and print the success message from the procedure
        for result in cursor.stored_results():
            message = result.fetchone()
            if message:
                print(f"\nStatus: {message[0]}")
                
        conn.commit()
    except mysql.connector.Error as err:
        if err.errno == 1452: # Foreign key constraint fail
            print("\nError: Operation failed. Ensure the Club ID exists.")
        elif err.errno == 1062: # Duplicate entry
             print(f"\nError: An entry with that Email or Phone Number already exists.")
        else:
            print(f"\nAn unexpected database error occurred: {err}.")
    finally:
        cursor.close()
        conn.close()

def add_club():
    """Adds a new club, with real-time validation for each field."""
    def get_non_empty_input(prompt):
        while True:
            user_input = input(prompt).strip()
            if user_input: return user_input
            else: print("Input cannot be empty. Please try again.")

    def get_validated_date(prompt):
        # Fix for request #1: Add today's date as a default
        today_str = date.today().isoformat()
        while True:
            date_str = input(f"{prompt} (YYYY-MM-DD) [Default: {today_str}]: ").strip()
            if not date_str:
                return today_str # Use default if input is empty
            try:
                # Validate the format if user provided one
                return date.fromisoformat(date_str)
            except ValueError:
                print("Invalid date format. Please use YYYY-MM-DD.")

    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- Add a New Club ---")
        club_id = get_non_empty_input("Enter Club ID (e.g., C006): ").upper()
        cursor.execute("SELECT Club_ID FROM CLUB WHERE Club_ID = %s", (club_id,))
        if cursor.fetchone():
            print(f"\nError: A club with ID '{club_id}' already exists. Aborting operation.")
            return

        name = get_non_empty_input("Enter Club Name: ")
        creation_date = get_validated_date("Enter Creation Date")
        club_type = get_non_empty_input("Enter Club Type (e.g., Technical, Hobby): ")
        faculty_id = get_non_empty_input("Enter Mentor's Faculty ID: ").upper()
        
        query = "INSERT INTO CLUB (Club_ID, Name, Creation_Date, Type, Faculty_ID) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (club_id, name, creation_date, club_type, faculty_id))
        conn.commit()
        print(f"\nSuccessfully added club: {name}")
    except mysql.connector.Error as err:
        # Fix for request #2: Clean up mentor ID error
        if err.errno == 1452: # Foreign key constraint fail
            print(f"\nError: No mentor found with Faculty ID '{faculty_id}'. Please check and try again.")
        elif err.errno == 1062: # Duplicate entry
            print(f"\nError: A club with the name '{name}' already exists.")
        else:
            print(f"\nAn unexpected database error occurred: {err}")
    finally:
        cursor.close()
        conn.close()

# ==============================================================================
# UPDATE Operations
# ==============================================================================

def update_member_phone():
    """Updates the phone number for a member after validating their existence."""
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- Update Member's Phone Number ---")
        srn = input("Enter the SRN of the member to update: ").upper().strip()

        cursor.execute("SELECT Ph_No FROM MEMBER WHERE SRN = %s", (srn,))
        result = cursor.fetchone()
        if not result:
            print(f"Error: No member found with SRN: {srn}. Aborting.")
            return

        current_phone = result[0]
        new_phone = input(f"Current phone is '{current_phone}'. Enter new phone number: ").strip()
        
        if not new_phone:
            print("Phone number cannot be empty. Aborting.")
            return
        
        if new_phone == current_phone:
            print("Phone number is the same. No changes made.")
            return

        query = "UPDATE MEMBER SET Ph_No = %s WHERE SRN = %s"
        cursor.execute(query, (new_phone, srn))
        conn.commit()
        print(f"Successfully updated phone number for SRN: {srn}")
    except mysql.connector.Error as err:
        if err.errno == 1062: # Duplicate entry
            print(f"\nError: That phone number is already in use by another member.")
        else:
            print(f"Error updating member phone: {err}")
    finally:
        cursor.close()
        conn.close()

def update_club_status():
    """Updates the status of a club after validating its existence."""
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- Update Club Status ---")
        club_id = input("Enter the Club ID to update: ").upper().strip()

        cursor.execute("SELECT Status FROM CLUB WHERE Club_ID = %s", (club_id,))
        result = cursor.fetchone()
        if not result:
            print(f"Error: No club found with ID: {club_id}. Aborting.")
            return

        current_status = result[0]
        print(f"\nCurrent status is '{current_status}'.")
        print("Options: 1. Active, 2. Inactive, 3. Dissolved")
        
        choice = input("Enter choice (1-3): ").strip()
        status_map = {'1': 'Active', '2': 'Inactive', '3': 'Dissolved'}
        new_status = status_map.get(choice)

        if not new_status:
            print("Invalid choice. Aborting.")
            return
            
        if new_status == current_status:
            print(f"Club status is already '{new_status}'. No changes made.")
            return

        query = "UPDATE CLUB SET Status = %s WHERE Club_ID = %s"
        cursor.execute(query, (new_status, club_id))
        conn.commit()
        print(f"Successfully updated status for Club ID: {club_id}")
    except mysql.connector.Error as err:
        print(f"Error updating club status: {err}")
    finally:
        cursor.close()
        conn.close()

# ==============================================================================
# DELETE Operations
# ==============================================================================

def delete_member():
    """
    Deletes a member after validating their existence.
    Triggers 'BeforeMemberDelete' to log the deletion.
    """
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- Delete a Member (Triggers Log) ---")
        srn = input("Enter the SRN of the member to delete: ").upper().strip()

        cursor.execute("SELECT F_Name, L_Name FROM MEMBER WHERE SRN = %s", (srn,))
        member = cursor.fetchone()
        if not member:
            print(f"Error: No member found with SRN: {srn}. Aborting.")
            return
        
        confirm = input(f"Are you sure you want to delete {member[0]} {member[1]} ({srn})? (yes/no): ").lower().strip()
        if confirm != 'yes':
            print("Deletion cancelled.")
            return

        query = "DELETE FROM MEMBER WHERE SRN = %s"
        cursor.execute(query, (srn,))
        conn.commit()
        print(f"Successfully deleted member with SRN: {srn}")
        print("This action has been logged.")
    except mysql.connector.Error as err:
        print(f"Error deleting member: {err}")
    finally:
        cursor.close()
        conn.close()

# Removed delete_club() per request #3

# ==============================================================================
# Advanced Operations (Triggers, Procedures, Functions)
# ==============================================================================

def assign_or_replace_core_head_role():
    """
    Assigns or replaces a core head role using the 'AssignOrReplaceCoreHead' procedure.
    Triggers 'AfterCoreHeadInsert' to update the member's designation.
    """
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor(dictionary=True) # Use dictionary cursor to get column names
    
    old_srn_in_role = None 
    v_club_id = None
    
    try:
        print("\n--- Assign or Replace a Core Head Role (Triggers Update) ---")
        p_core_id = input("Enter Core ID (e.g., CR01): ").upper().strip()
        
        # Get the club ID associated with this core
        cursor.execute("SELECT Club_ID FROM CORE WHERE Core_ID = %s", (p_core_id,))
        core_row = cursor.fetchone()
        if not core_row:
            print(f"Error: Core ID '{p_core_id}' not found. Aborting.")
            return
        v_club_id = core_row['Club_ID']
        print(f"This role is for Club ID: {v_club_id}")

        # --- Fetch and display existing roles ---
        cursor.execute("SELECT Role, SRN FROM CORE_HEADS WHERE Core_ID = %s", (p_core_id,))
        roles = cursor.fetchall()
        
        if not roles:
            print(f"No roles found for Core ID {p_core_id}. You can add a new role.")
            p_role = input("Enter the new Role to create (e.g., Club Head): ").strip()
            if not p_role:
                print("Role cannot be empty. Aborting.")
                return
        else:
            print("\nCurrent roles for this committee:")
            for i, role in enumerate(roles):
                print(f"  {i + 1}: {role['Role']} (Held by: {role['SRN']})")
            
            while True:
                try:
                    choice = int(input(f"Choose the number of the role to replace (1-{len(roles)}): "))
                    if 1 <= choice <= len(roles):
                        p_role = roles[choice - 1]['Role']
                        old_srn_in_role = roles[choice - 1]['SRN']
                        break
                    else:
                        print(f"Invalid number. Please enter a value between 1 and {len(roles)}.")
                except ValueError:
                    print("Please enter a number.")
        # --- END OF ROLE LOGIC ---

        p_new_srn = input(f"Enter Member's SRN to assign the '{p_role}' role to: ").upper().strip()
        
        # Check if member exists
        cursor.execute("SELECT F_Name FROM MEMBER WHERE SRN = %s", (p_new_srn,))
        if not cursor.fetchone():
            print(f"Error: No Member found with SRN: {p_new_srn}. Aborting.")
            return
            
        # Fix for request #4: Check if member is part of the correct club
        cursor.execute(
            "SELECT * FROM JOINS_CLUB WHERE SRN = %s AND Club_ID = %s", 
            (p_new_srn, v_club_id)
        )
        if not cursor.fetchone():
            print(f"Error: Member {p_new_srn} is not a part of club {v_club_id}. Cannot assign role.")
            return

        if old_srn_in_role and p_new_srn == old_srn_in_role:
            print(f"Member {p_new_srn} already holds this role. No changes made.")
            return

        args = [p_core_id, p_new_srn, p_role]
        
        # Reconnect with a standard cursor for callproc
        cursor.close()
        cursor = conn.cursor()
        
        # Call the procedure
        cursor.callproc('AssignOrReplaceCoreHead', args)
        
        # Fetch and print the success message from the procedure
        for result in cursor.stored_results():
            message = result.fetchone()
            if message:
                print(f"\nStatus: {message[0]}")
                
        conn.commit()

        # --- Cross-Verifying Changes (Trigger verification) ---
        print("\n--- Cross-Verifying Changes (from Trigger) ---")
        cursor.execute("SELECT F_Name, Designation FROM MEMBER WHERE SRN = %s", (p_new_srn,))
        new_head = cursor.fetchone()
        if new_head:
            print(f"VERIFIED (New Head): {new_head[0]} ({p_new_srn}) designation is now '{new_head[1]}'.")
            
        if old_srn_in_role and old_srn_in_role != p_new_srn:
             cursor.execute("SELECT F_Name, Designation FROM MEMBER WHERE SRN = %s", (old_srn_in_role,))
             old_head = cursor.fetchone()
             if old_head:
                 print(f"VERIFIED (Old Head): {old_head[0]} ({old_srn_in_role}) designation is now '{old_head[1]}'.")

    except mysql.connector.Error as err:
        if err.errno == 1452: # Foreign key constraint fail
            print(f"\nError: Operation failed. Ensure the Core ID and SRN exist.")
        elif err.errno == 1062: # Duplicate entry
             print(f"\nError: This member already holds a role in this committee, or this role is already assigned.")
        else:
            print(f"Error assigning role: {err}. Transaction was rolled back.")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()


def get_club_members():
    """Calls 'GetClubMembers' procedure to get all members of a club."""
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- Get Club Members (Procedure) ---")
        club_id = input("Enter the Club ID to get its members: ").upper().strip()
        cursor.callproc('GetClubMembers', [club_id])
        
        print(f"\nMembers of Club {club_id}:")
        found = False
        for result in cursor.stored_results():
            rows = result.fetchall()
            if not rows: continue
            found = True
            # Use the helper function to print results correctly
            print_query_results(rows, result.description)
            
        if not found:
            print("No members found for this club or club does not exist.")
            
    except mysql.connector.Error as err:
        print(f"Error calling procedure: {err}")
    finally:
        cursor.close()
        conn.close()

def get_club_event_count():
    """Calls 'GetClubEventCount' function to get the number of events for a club."""
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- Get Club Event Count (Function) ---")
        club_id = input("Enter the Club ID to count its events: ").upper().strip()
        
        query = "SELECT GetClubEventCount(%s)"
        cursor.execute(query, (club_id,))
        result = cursor.fetchone()
        
        if result:
            print(f"\nClub {club_id} has hosted {result[0]} event(s).")
        else:
            print(f"\nCould not retrieve count for Club {club_id}.")
            
    except mysql.connector.Error as err:
        print(f"Error calling function: {err}")
    finally:
        cursor.close()
        conn.close()

# ==============================================================================
# Queries from Project Guidelines
# ==============================================================================

def get_clubs_with_above_average_events():
    """Calls 'GetClubsWithAboveAverageEvents' procedure (Nested Query)."""
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- Find Events with Above-Average Turnout (Nested Query) ---")
        cursor.callproc('GetClubsWithAboveAverageEvents')
        
        print(f"\nEvents with turnout higher than the average of all events:")
        found = False
        for result in cursor.stored_results():
            rows = result.fetchall()
            if not rows: continue
            found = True
            # Use the helper function to print results correctly
            print_query_results(rows, result.description)
            
        if not found:
            print("No events found with above-average turnout.")
            
    except mysql.connector.Error as err:
        print(f"Error calling procedure: {err}")
    finally:
        cursor.close()
        conn.close()

def list_events_with_club_names():
    """Lists all events and their organizing club (Join Query)."""
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- List Events with Club Names (Join Query) ---")
        # Fix for request #5: Format date
        query = """
        SELECT 
            E.Name AS Event_Name, 
            C.Name AS Club_Name, 
            DATE_FORMAT(E.Date, '%Y-%m-%d') AS Date, 
            E.Location
        FROM EVENT E 
        JOIN CLUB C ON E.Club_ID = C.Club_ID 
        ORDER BY E.Date DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        
        # Use the helper function to print results correctly
        print_query_results(rows, cursor.description)

    except mysql.connector.Error as err:
        print(f"Error executing join query: {err}")
    finally:
        cursor.close()
        conn.close()

def count_members_by_department():
    """Counts members in each department (Aggregate Query)."""
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- Member Count by Department (Aggregate Query) ---")
        query = """
        SELECT Dept, COUNT(*) AS Number_of_Members
        FROM MEMBER 
        GROUP BY Dept 
        ORDER BY Number_of_Members DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()

        # Use the helper function to print results correctly
        print_query_results(rows, cursor.description)
        
    except mysql.connector.Error as err:
        print(f"Error executing aggregate query: {err}")
    finally:
        cursor.close()
        conn.close()
        
def get_member_club_count():
    """Calls 'GetMemberClubCount' function (Aggregate Query)."""
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        print("\n--- Get Member's Club Count (Function) ---")
        srn = input("Enter the Member's SRN to count their clubs: ").upper().strip()
        
        query = "SELECT GetMemberClubCount(%s)"
        cursor.execute(query, (srn,))
        result = cursor.fetchone()
        
        if result:
            print(f"\nMember {srn} is a part of {result[0]} club(s).")
        else:
            # This can happen if the SRN does not exist, as COUNT(*) will return 0
            print(f"\nMember {srn} is a part of 0 clubs (or does not exist).")
            
    except mysql.connector.Error as err:
        print(f"Error calling function: {err}")
    finally:
        cursor.close()
        conn.close()
        
# ==============================================================================
# Menu and Main Loop
# ==============================================================================

def login():
    """Prompts user for credentials and attempts to connect, storing them globally."""
    global CURRENT_USER, CURRENT_PASSWORD
    try:
        print("\n--- Club Management System Login ---")
        username = input("Enter username: ")
        password = input("Enter password: ") # Reverted to standard input
        
        conn_test = mysql.connector.connect(
            host="localhost", 
            user=username, 
            password=password,
            database="Club_Management_System", 
            auth_plugin='mysql_native_password'
        )
        print(f"\nLogin successful. Welcome, {username}!")
        conn_test.close()
        CURRENT_USER, CURRENT_PASSWORD = username, password
        return True
    except mysql.connector.Error as err:
        print(f"\nLogin failed. Error: {err}")
        return False

def print_menu():
    """Prints the main menu for the application."""
    print("\n" + "="*50)
    print("           Club Management System Menu")
    print(f"         (Connected as: {CURRENT_USER})")
    print("="*50)
    print("--- Viewing Options ---")
    print("1. View Members (with Club List)")
    print("2. View Clubs")
    print("3. View Events (Formatted Date/Time)")
    print("4. View Mentors")
    print("5. View Club Core Heads (Detailed)")
    print("6. View Deleted Members Log (Trigger Test)")
    
    # --- Check if user is an admin to show C/U/D options ---
    if CURRENT_USER != 'member_user':
        print("\n--- Data Management (CRUD) ---")
        print("7. Add New Member and Enroll in Club (Procedure)")
        print("8. Add New Club")
        print("9. Update Member Phone Number")
        print("10. Update Club Status")
        print("11. Delete Member (Triggers Log)")
        
        print("\n--- Advanced Admin Features ---")
        print("12. Assign/Replace Core Head Role (Triggers Update)")
    
    # --- Reports are visible to all users ---
    print("\n--- Reports ---")
    print("13. Get Members of a Club (Procedure)")
    print("14. Get Club's Event Count (Function)")
    print("15. Member Count by Department (Aggregate Query)")
    print("16. List Events with Club Names (Join Query)")
    print("17. Events with Above-Average Turnout (Nested Query)")
    print("18. Get Member's Club Count (Function)")
    print("\n0. Exit")
    print("="*50)

def main():
    """Main function to run the application loop."""
    # --- FIX: Moved global declaration to the top of the function ---
    global CURRENT_USER, CURRENT_PASSWORD
    
    while True:
        if login(): break
        else:
            if input("Try again? (yes/no): ").lower().strip() != 'yes':
                print("Exiting application. Goodbye!")
                return
    
    while True:
        print_menu()
        choice = input("Enter your choice: ")
        
        # --- Define actions available to ALL users ---
        actions = {
            '1': lambda: view_table('MEMBER'), 
            '2': lambda: view_table('CLUB'),
            '3': lambda: view_table('EVENT'), 
            '4': lambda: view_table('MENTOR'),
            '5': lambda: view_table('CORE_HEADS'),
            '6': lambda: view_table('DELETED_MEMBERS_LOG'),
            '13': get_club_members, 
            '14': get_club_event_count,
            '15': count_members_by_department,
            '16': list_events_with_club_names,
            '17': get_clubs_with_above_average_events,
            '18': get_member_club_count,
        }
        
        # --- Add admin-only actions if user is not 'member_user' ---
        if CURRENT_USER != 'member_user':
            admin_actions = {
                '7': add_member_and_join_club,
                '8': add_club, 
                '9': update_member_phone, 
                '10': update_club_status,
                '11': delete_member,
                '12': assign_or_replace_core_head_role,
            }
            actions.update(admin_actions)
        
        if choice == '0':
            # global CURRENT_USER, CURRENT_PASSWORD # This line is now at the top of main()
            print(f"Logging out {CURRENT_USER}. Goodbye!")
            CURRENT_USER, CURRENT_PASSWORD = None, None
            break
            
        action = actions.get(choice)
        if action:
            try:
                action()
            except mysql.connector.Error as err:
                # Catch database-level permission errors
                if err.errno == 1142: # COMMAND DENIED
                    print(f"\nError: Permission denied. Your user '{CURRENT_USER}' does not have rights to perform this action.")
                else:
                    print(f"\n[UNHANDLED DATABASE ERROR]: {err}")
            except Exception as e:
                print(f"\n[UNHANDLED PYTHON ERROR]: {e}")
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()


