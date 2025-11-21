-- =====================================================================
-- Schema Definition
-- =====================================================================
CREATE DATABASE IF NOT EXISTS Club_Management_System;
USE Club_Management_System;

CREATE TABLE MENTOR (
    Faculty_ID VARCHAR(10) PRIMARY KEY,
    F_Name VARCHAR(50) NOT NULL,
    L_Name VARCHAR(50) NOT NULL,
    Ph_No VARCHAR(15) NOT NULL UNIQUE,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Dept VARCHAR(50) NOT NULL
);

CREATE TABLE CLUB (
    Club_ID VARCHAR(10) PRIMARY KEY,
    Name VARCHAR(100) NOT NULL UNIQUE,
    Creation_Date DATE NOT NULL,
    Type VARCHAR(50),
    Status VARCHAR(20) DEFAULT 'Active' CHECK (Status IN ('Active', 'Inactive', 'Dissolved')),
    Faculty_ID VARCHAR(10),
    FOREIGN KEY (Faculty_ID) REFERENCES MENTOR(Faculty_ID) ON DELETE SET NULL ON UPDATE CASCADE
);

CREATE TABLE MEMBER (
    SRN VARCHAR(13) PRIMARY KEY,
    F_Name VARCHAR(50) NOT NULL,
    L_Name VARCHAR(50) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Ph_No VARCHAR(15) NOT NULL UNIQUE,
    Dept VARCHAR(50) NOT NULL,
    Sem INT NOT NULL CHECK (Sem > 0 AND Sem <= 8),
    Section CHAR(1) NOT NULL,
    Designation VARCHAR(50) DEFAULT 'Member' NOT NULL
);

CREATE TABLE MEMBER_ACTIVE_YEARS (
    SRN VARCHAR(13),
    Active_Year INT,
    PRIMARY KEY (SRN, Active_Year),
    FOREIGN KEY (SRN) REFERENCES MEMBER(SRN) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE EVENT (
    Event_ID VARCHAR(10) PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Date DATE NOT NULL,
    Time TIME NOT NULL,
    Location VARCHAR(100) NOT NULL,
    Description TEXT,
    Turnout INT,
    Status VARCHAR(20) DEFAULT 'Upcoming' CHECK (Status IN ('Upcoming', 'Completed', 'Cancelled')),
    Club_ID VARCHAR(10) NOT NULL,
    FOREIGN KEY (Club_ID) REFERENCES CLUB(Club_ID) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE CORE (
    Core_ID VARCHAR(10) PRIMARY KEY,
    Active_Year INT NOT NULL,
    Club_ID VARCHAR(10) NOT NULL,
    FOREIGN KEY (Club_ID) REFERENCES CLUB(Club_ID) ON DELETE CASCADE,
    UNIQUE (Active_Year, Club_ID)
);

CREATE TABLE CORE_HEADS (
    Core_ID VARCHAR(10),
    SRN VARCHAR(13),
    Role VARCHAR(50) NOT NULL,
    PRIMARY KEY (Core_ID, SRN),
    UNIQUE (Core_ID, Role),
    FOREIGN KEY (Core_ID) REFERENCES CORE(Core_ID) ON DELETE CASCADE,
    FOREIGN KEY (SRN) REFERENCES MEMBER(SRN) ON DELETE CASCADE
);

CREATE TABLE CLUB_MERCH (
    Club_ID VARCHAR(10),
    Merch_Item VARCHAR(100),
    PRIMARY KEY (Club_ID, Merch_Item),
    FOREIGN KEY (Club_ID) REFERENCES CLUB(Club_ID) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE JOINS_CLUB (
    SRN VARCHAR(13),
    Club_ID VARCHAR(10),
    Join_Date DATE NOT NULL,
    PRIMARY KEY (SRN, Club_ID),
    FOREIGN KEY (SRN) REFERENCES MEMBER(SRN) ON DELETE CASCADE,
    FOREIGN KEY (Club_ID) REFERENCES CLUB(Club_ID) ON DELETE CASCADE
);

CREATE TABLE PART_OF (
    SRN VARCHAR(13),
    Core_ID VARCHAR(10),
    PRIMARY KEY (SRN, Core_ID),
    FOREIGN KEY (SRN) REFERENCES MEMBER(SRN) ON DELETE CASCADE,
    FOREIGN KEY (Core_ID) REFERENCES CORE(Core_ID) ON DELETE CASCADE
);

CREATE TABLE HANDLED_BY (
    SRN VARCHAR(13),
    Event_ID VARCHAR(10),
    PRIMARY KEY (SRN, Event_ID),
    FOREIGN KEY (SRN) REFERENCES MEMBER(SRN) ON DELETE CASCADE,
    FOREIGN KEY (Event_ID) REFERENCES EVENT(Event_ID) ON DELETE CASCADE
);

CREATE TABLE DELETED_MEMBERS_LOG (
    Log_ID INT AUTO_INCREMENT PRIMARY KEY,
    SRN VARCHAR(13),
    F_Name VARCHAR(50),
    L_Name VARCHAR(50),
    Email VARCHAR(100),
    Deletion_Timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================================
-- Sample Data Insertion
-- =====================================================================
INSERT INTO MENTOR VALUES
('F001', 'Rajesh', 'Kumar', '9876543210', 'rajesh.k@university.edu', 'Computer Science'),
('F002', 'Sunita', 'Sharma', '9876543211', 'sunita.s@university.edu', 'Electronics'),
('F003', 'Amit', 'Patel', '9876543212', 'amit.p@university.edu', 'Mechanical'),
('F004', 'Priya', 'Singh', '9876543213', 'priya.s@university.edu', 'Computer Science'),
('F005', 'Deepak', 'Verma', '9876543214', 'deepak.v@university.edu', 'Civil');

INSERT INTO CLUB VALUES
('C001', 'CodeBreakers', '2018-08-20', 'Technical', 'Active', 'F001'),
('C002', 'Robotics Club', '2019-01-15', 'Technical', 'Active', 'F002'),
('C003', 'AutoBots', '2017-09-01', 'Technical', 'Active', 'F003'),
('C004', 'The Quill', '2020-02-11', 'Literary', 'Active', 'F004'),
('C005', 'Shutterbugs', '2018-11-25', 'Hobby', 'Active', 'F001');

INSERT INTO MEMBER VALUES
('PES2UG23CS001', 'Arjun', 'Reddy', 'arjun.r@student.edu', '8123456780', 'Computer Science', 3, 'A', 'Club Head'),
('PES2UG23CS002', 'Sneha', 'Gupta', 'sneha.g@student.edu', '8123456781', 'Computer Science', 3, 'B', 'Design Head'),
('PES2UG23EE003', 'Vikram', 'Rathod', 'vikram.r@student.edu', '8123456782', 'Electronics', 5, 'C', 'SMM Head'),
('PES2UG23ME004', 'Pooja', 'Hegde', 'pooja.h@student.edu', '8123456783', 'Mechanical', 5, 'A', 'Member'),
('PES2UG23CS005', 'Rohan', 'Bose', 'rohan.b@student.edu', '8123456784', 'Computer Science', 3, 'A', 'Member');

INSERT INTO MEMBER_ACTIVE_YEARS VALUES
('PES2UG23CS001', 2022), 
('PES2UG23CS001', 2023), 
('PES2UG23CS002', 2023), 
('PES2UG23EE003', 2022), 
('PES2UG23EE003', 2023);

INSERT INTO EVENT VALUES
('E001', 'Hackathon 5.0', '2023-10-25', '09:00:00', 'CS Block Auditorium', '24-hour coding competition', 150, 'Completed', 'C001'),
('E002', 'RoboWars', '2023-11-10', '10:00:00', 'Mechanical Block Workshop', 'Robot combat competition', 200, 'Upcoming', 'C002'),
('E003', 'Poetry Slam', '2023-09-15', '15:00:00', 'Library Hall', 'A competitive art of performance poetry', 75, 'Completed', 'C004'),
('E004', 'PhotoWalk', '2024-01-20', '08:00:00', 'Campus Gardens', 'A walk to capture the beauty of the campus', 50, 'Upcoming', 'C005'),
('E005', 'Intro to Competitive Programming', '2023-08-30', '17:00:00', 'CS Block, Room 501', 'A workshop for beginners', 120, 'Completed', 'C001');

INSERT INTO CORE VALUES
('CR01', 2023, 'C001'), 
('CR02', 2023, 'C002'), 
('CR03', 2023, 'C004'), 
('CR04', 2023, 'C005'), 
('CR05', 2022, 'C003');

INSERT INTO CORE_HEADS VALUES
('CR01', 'PES2UG23CS001', 'Club Head'), 
('CR01', 'PES2UG23CS002', 'Design Head'), 
('CR01', 'PES2UG23EE003', 'SMM Head'), 
('CR04', 'PES2UG23CS005', 'Club Head');

INSERT INTO CLUB_MERCH VALUES
('C001', 'T-Shirt'), 
('C001', 'Stickers'), 
('C002', 'Hoodie'), 
('C004', 'Diary'), 
('C005', 'Camera Strap');

INSERT INTO JOINS_CLUB VALUES 
('PES2UG23CS001', 'C001', '2023-02-10'), 
('PES2UG23CS002', 'C001', '2023-02-10'), 
('PES2UG23EE003', 'C001', '2023-02-12'), 
('PES2UG23EE003', 'C002', '2023-03-05'), 
('PES2UG23ME004', 'C003', '2023-01-20'),
('PES2UG23CS005', 'C002', '2023-01-20');

INSERT INTO PART_OF VALUES
('PES2UG23CS001', 'CR01'), 
('PES2UG23CS002', 'CR01'), 
('PES2UG23EE003', 'CR01'), 
('PES2UG23CS005', 'CR04'), 
('PES2UG23ME004', 'CR02');

INSERT INTO HANDLED_BY VALUES
('PES2UG23CS001', 'E001'), 
('PES2UG23CS002', 'E001'), 
('PES2UG23EE003', 'E001'), 
('PES2UG23CS005', 'E001'), 
('PES2UG23EE003', 'E002');

-- =====================================================================
-- Stored Procedures, Functions, and Triggers
-- =====================================================================
DELIMITER $$

-- Procedure 1
DROP PROCEDURE IF EXISTS AssignOrReplaceCoreHead;
CREATE PROCEDURE AssignOrReplaceCoreHead(IN p_core_id VARCHAR(10), IN p_new_srn VARCHAR(13), IN p_role VARCHAR(50))
BEGIN
    DECLARE old_srn_in_role VARCHAR(13) DEFAULT NULL;
    DECLARE v_active_year INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; SELECT 'An error occurred. The role assignment has been rolled back.' AS Status; END;
    SELECT Active_Year INTO v_active_year FROM CORE WHERE Core_ID = p_core_id;
    SELECT SRN INTO old_srn_in_role FROM CORE_HEADS WHERE Core_ID = p_core_id AND Role = p_role;
    START TRANSACTION;
    IF old_srn_in_role IS NOT NULL THEN
        DELETE FROM CORE_HEADS WHERE SRN = old_srn_in_role AND Core_ID = p_core_id AND Role = p_role;
        IF (SELECT COUNT(*) FROM CORE_HEADS WHERE SRN = old_srn_in_role) = 0 THEN
            UPDATE MEMBER SET Designation = 'Member' WHERE SRN = old_srn_in_role;
        END IF;
    END IF;
    INSERT INTO CORE_HEADS (Core_ID, SRN, Role) VALUES (p_core_id, p_new_srn, p_role);
    INSERT IGNORE INTO MEMBER_ACTIVE_YEARS (SRN, Active_Year) VALUES (p_new_srn, v_active_year);
    COMMIT;
    SELECT CONCAT('Success! Assigned ', p_role, ' to ', p_new_srn, '. Previous holder demoted if they have no other roles.') AS Status;
END$$

-- Procedure 2
DROP PROCEDURE IF EXISTS GetClubMembers;
CREATE PROCEDURE GetClubMembers(IN club_id_param VARCHAR(10))
BEGIN
    -- This procedure uses a JOIN
    SELECT m.SRN, m.F_Name, m.L_Name, m.Email, m.Dept FROM MEMBER m JOIN JOINS_CLUB jc ON m.SRN = jc.SRN WHERE jc.Club_ID = club_id_param;
END$$

-- Procedure 3
DROP PROCEDURE IF EXISTS EnrollNewMember;
CREATE PROCEDURE EnrollNewMember(IN p_SRN VARCHAR(13), IN p_F_Name VARCHAR(50), IN p_L_Name VARCHAR(50), IN p_Email VARCHAR(100), IN p_Ph_No VARCHAR(15), IN p_Dept VARCHAR(50), IN p_Sem INT, IN p_Section CHAR(1), IN p_Club_ID VARCHAR(10), IN p_Join_Date DATE)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; SELECT 'An error occurred. Transaction rolled back.' AS Status; END;
    START TRANSACTION;
    INSERT INTO MEMBER (SRN, F_Name, L_Name, Email, Ph_No, Dept, Sem, Section) VALUES (p_SRN, p_F_Name, p_L_Name, p_Email, p_Ph_No, p_Dept, p_Sem, p_Section);
    INSERT INTO JOINS_CLUB (SRN, Club_ID, Join_Date) VALUES (p_SRN, p_Club_ID, p_Join_Date);
    COMMIT;
    SELECT 'New member successfully enrolled.' AS Status;
END$$

-- Procedure 4 
DROP PROCEDURE IF EXISTS GetClubsWithAboveAverageEvents;
CREATE PROCEDURE GetClubsWithAboveAverageEvents()
BEGIN
    SELECT
        c.Name AS Club_Name,
        e.Name AS Event_Name,
        e.Turnout
    FROM EVENT e
    JOIN CLUB c ON e.Club_ID = c.Club_ID
    WHERE e.Turnout > (
        SELECT AVG(Turnout)
        FROM EVENT
    )
    ORDER BY e.Turnout DESC;
END$$

-- Function 1
DROP FUNCTION IF EXISTS GetClubEventCount;
CREATE FUNCTION GetClubEventCount(club_id_param VARCHAR(10)) RETURNS INT DETERMINISTIC
BEGIN
    DECLARE event_count INT;
    SELECT COUNT(*) INTO event_count FROM EVENT WHERE Club_ID = club_id_param;
    RETURN event_count;
END$$

-- Function 2
DROP FUNCTION IF EXISTS GetMemberClubCount;
CREATE FUNCTION GetMemberClubCount(p_SRN VARCHAR(13)) RETURNS INT DETERMINISTIC
BEGIN
    DECLARE club_count INT;
    -- This function uses an AGGREGATE query (COUNT)
    SELECT COUNT(*) INTO club_count FROM JOINS_CLUB WHERE SRN = p_SRN;
    RETURN club_count;
END$$

-- Trigger 1
DROP TRIGGER IF EXISTS AfterCoreHeadInsert;
CREATE TRIGGER AfterCoreHeadInsert AFTER INSERT ON CORE_HEADS FOR EACH ROW
BEGIN
    UPDATE MEMBER SET Designation = NEW.Role WHERE SRN = NEW.SRN;
END$$

-- Trigger 2
DROP TRIGGER IF EXISTS BeforeMemberDelete;
CREATE TRIGGER BeforeMemberDelete BEFORE DELETE ON MEMBER FOR EACH ROW
BEGIN
    -- This trigger logs the details of the member being deleted into the audit table
    INSERT INTO DELETED_MEMBERS_LOG (SRN, F_Name, L_Name, Email)
    VALUES (OLD.SRN, OLD.F_Name, OLD.L_Name, OLD.Email);
END$$

DELIMITER ;

-- =====================================================================
-- User Creation and Privileges
-- =====================================================================
-- Drop users if they already exist to make the script re-runnable
DROP USER IF EXISTS 'club_admin'@'localhost';
DROP USER IF EXISTS 'member_user'@'localhost';

-- Create an admin user who has full control over the database.
CREATE USER 'club_admin'@'localhost' IDENTIFIED BY '9148922655';
GRANT ALL PRIVILEGES ON Club_Management_System.* TO 'club_admin'@'localhost';

-- Create a limited user for a typical club member.
CREATE USER 'member_user'@'localhost' IDENTIFIED BY '9060124455';

-- Grant read-only access to most tables for the member user.
GRANT SELECT ON Club_Management_System.MENTOR TO 'member_user'@'localhost';
GRANT SELECT ON Club_Management_System.CLUB TO 'member_user'@'localhost';
GRANT SELECT ON Club_Management_System.MEMBER TO 'member_user'@'localhost';
GRANT SELECT ON Club_Management_System.EVENT TO 'member_user'@'localhost';
GRANT SELECT ON Club_Management_System.CORE TO 'member_user'@'localhost';
GRANT SELECT ON Club_Management_System.CORE_HEADS TO 'member_user'@'localhost';
GRANT SELECT ON Club_Management_System.JOINS_CLUB TO 'member_user'@'localhost';
GRANT SELECT ON Club_Management_System.CLUB_MERCH TO 'member_user'@'localhost';
-- NEW: Grant select on the new log table
GRANT SELECT ON Club_Management_System.DELETED_MEMBERS_LOG TO 'member_user'@'localhost';


-- Grant permission to execute procedures that a member might need.
GRANT EXECUTE ON PROCEDURE Club_Management_System.GetClubMembers TO 'member_user'@'localhost';
GRANT EXECUTE ON FUNCTION Club_Management_System.GetClubEventCount TO 'member_user'@'localhost';

-- NEW: Grant execute on the new procedures (replaces the old one)
GRANT EXECUTE ON PROCEDURE Club_Management_System.GetClubsWithAboveAverageEvents TO 'member_user'@'localhost';

-- NEW: Grant execute on the new function
GRANT EXECUTE ON FUNCTION Club_Management_System.GetMemberClubCount TO 'member_user'@'localhost';

-- Ensure changes to privileges are applied.
FLUSH PRIVILEGES;

-- for issues with python
-- ALTER USER 'club_admin'@'localhost' IDENTIFIED WITH mysql_native_password BY '9148922655';
-- ALTER USER 'member_user'@'localhost' IDENTIFIED WITH mysql_native_password BY '9060124455';
