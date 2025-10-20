CREATE DATABASE car_repair_workshop;

CREATE TABLE workshops (
    workshop_code SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    address TEXT NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(100),
    created_date DATE DEFAULT CURRENT_DATE
);

CREATE TABLE teams (
    team_code SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    specialization VARCHAR(100),
    created_date DATE DEFAULT CURRENT_DATE
);

CREATE TABLE cars (
    car_code SERIAL PRIMARY KEY,
    vin VARCHAR(17) NOT NULL UNIQUE,  
    engine_number VARCHAR(50),
    owner_name VARCHAR(100) NOT NULL,
    owner_phone VARCHAR(20),
    brand VARCHAR(50) NOT NULL,
    model VARCHAR(50) NOT NULL,
    year INTEGER CHECK (year BETWEEN 1900 AND EXTRACT(YEAR FROM CURRENT_DATE)),
    license_plate VARCHAR(15) UNIQUE
);

CREATE TABLE malfunctions (
    malfunction_code SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    work_cost DECIMAL(10,2) NOT NULL CHECK (work_cost >= 0),
    estimated_hours INTEGER CHECK (estimated_hours > 0),
    description TEXT
);

CREATE TABLE staff (
    workshop_code INTEGER NOT NULL,
    inn VARCHAR(12) NOT NULL,  
    team_code INTEGER NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    position VARCHAR(50) NOT NULL,
    hire_date DATE DEFAULT CURRENT_DATE,
    salary DECIMAL(10,2) CHECK (salary >= 0),
    PRIMARY KEY (workshop_code, inn),
    FOREIGN KEY (workshop_code) REFERENCES workshops(workshop_code) ON DELETE CASCADE,
    FOREIGN KEY (team_code) REFERENCES teams(team_code) ON DELETE RESTRICT
);

CREATE TABLE repairs (
    repair_id SERIAL PRIMARY KEY,
    car_code INTEGER NOT NULL,
    malfunction_code INTEGER NOT NULL,
    workshop_code INTEGER NOT NULL,
    team_code INTEGER NOT NULL,
    start_date DATE NOT NULL DEFAULT CURRENT_DATE,
    end_date DATE,
    status VARCHAR(20) DEFAULT 'в работе' CHECK (status IN ('в работе', 'завершен', 'отменен')),
    actual_hours INTEGER CHECK (actual_hours > 0),
    FOREIGN KEY (car_code) REFERENCES cars(car_code) ON DELETE CASCADE,
    FOREIGN KEY (malfunction_code) REFERENCES malfunctions(malfunction_code) ON DELETE RESTRICT,
    FOREIGN KEY (workshop_code) REFERENCES workshops(workshop_code) ON DELETE CASCADE,
    FOREIGN KEY (team_code) REFERENCES teams(team_code) ON DELETE RESTRICT
);

CREATE TABLE parts (
    part_id SERIAL PRIMARY KEY,
    repair_id INTEGER NOT NULL,
    part_name VARCHAR(100) NOT NULL,
    part_number VARCHAR(50),
    price DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    FOREIGN KEY (repair_id) REFERENCES repairs(repair_id) ON DELETE CASCADE
);

CREATE INDEX idx_repairs_car_code ON repairs(car_code);
CREATE INDEX idx_repairs_dates ON repairs(start_date, end_date);
CREATE INDEX idx_repairs_status ON repairs(status);
CREATE INDEX idx_parts_repair_id ON parts(repair_id);
CREATE INDEX idx_staff_team ON staff(team_code);
CREATE INDEX idx_cars_vin ON cars(vin);
CREATE INDEX idx_cars_owner ON cars(owner_name);

CREATE VIEW repair_costs AS
SELECT 
    r.repair_id,
    c.brand,
    c.model,
    c.license_plate,
    m.work_cost as labor_cost,
    COALESCE(SUM(p.price * p.quantity), 0) as parts_cost,
    (m.work_cost + COALESCE(SUM(p.price * p.quantity), 0)) as total_cost
FROM repairs r
JOIN cars c ON r.car_code = c.car_code
JOIN malfunctions m ON r.malfunction_code = m.malfunction_code
LEFT JOIN parts p ON r.repair_id = p.repair_id
GROUP BY r.repair_id, c.brand, c.model, c.license_plate, m.work_cost;

CREATE VIEW active_repairs AS
SELECT * FROM repairs WHERE status = 'в работе';


CREATE VIEW team_performance AS
SELECT 
    t.team_code,
    t.name as team_name,
    COUNT(r.repair_id) as total_repairs,
    AVG(r.actual_hours) as avg_repair_hours,
    SUM(m.work_cost) as total_work_cost
FROM teams t
LEFT JOIN repairs r ON t.team_code = r.team_code
LEFT JOIN malfunctions m ON r.malfunction_code = m.malfunction_code
WHERE r.end_date IS NOT NULL
GROUP BY t.team_code, t.name
HAVING COUNT(r.repair_id) > 0

CREATE OR REPLACE FUNCTION update_repair_end_date()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status = 'завершен' AND OLD.status != 'завершен' THEN
        NEW.end_date = CURRENT_DATE;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_repair_completion
    BEFORE UPDATE ON repairs
    FOR EACH ROW
    EXECUTE FUNCTION update_repair_end_date();
	
INSERT INTO workshops (name, address, phone_number) VALUES 
('Главная СТО', 'ул. Промышленная, 1', '+7-999-999-999-99'),
('Ремонт машин', 'ул. Володаркого, 15', '+7-999-123-45-68');

INSERT INTO teams (name, specialization) VALUES 
('Бригада №1', 'Двигатель и трансмиссия'),
('Бригада №2', 'Кузовной ремонт'),
('Бригада №3', 'Электрика и электроника');

INSERT INTO cars (vin, engine_number, owner_name, brand, model, year, license_plate) VALUES 
('XW8AB45D5KA123456', 'ENG123456', 'Иванов Иван', 'Lada', 'Granta', 2018, 'А123БВ18'),
('Z94CB41BAER321654', 'ENG654321', 'Петров Петр', 'Renault', 'Sandero Stepway', 2020, 'О456ТУ18');

INSERT INTO malfunctions (name, work_cost, estimated_hours) VALUES 
('Замена масла двигателя', 1500.00, 1),
('Ремонт тормозной системы', 5000.00, 3),
('Замена лобового стекла', 8000.00, 2),
('Ремонт электрооборудования', 3500.00, 4);

INSERT INTO staff (workshop_code, inn, team_code, full_name, position) VALUES 
(1, '123456789012', 1, 'Сидоров Алексей', 'Механик'),
(1, '123456789013', 1, 'Кузнецов Дмитрий', 'Старший механик'),
(1, '123456789014', 2, 'Васильев Михаил', 'Маляр');


INSERT INTO repairs (car_code, malfunction_code, workshop_code, team_code, start_date, end_date, status, actual_hours)
VALUES (1, 1, 1, 1, '2024-01-10', '2024-01-12', 'завершен', 2);

INSERT INTO repairs (car_code, malfunction_code, workshop_code, team_code, start_date, status, actual_hours)
VALUES (2, 2, 1, 2, '2024-01-15', 'в работе', 1);

SELECT * FROM team_performance;
SELECT * FROM repair_costs;

SELECT * FROM repair_costs ORDER BY total_cost DESC;
SELECT * FROM team_performance ORDER BY total_repairs DESC;
