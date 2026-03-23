CREATE TABLE employee (
    id INT PRIMARY KEY,
    aadhar BIGINT,
    age SMALLINT,
    salery NUMERIC(10,2),

    gender CHAR(1),
    firstname VARCHAR(255),
    lastname VARCHAR(255),
    address TEXT,

    dob DATE,
    doj DATE,

    active BOOLEAN
);

--drop table employee;

select * from employee;