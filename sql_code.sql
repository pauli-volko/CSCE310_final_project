-- A document to store all the sql code. Not used to run anything --

create database final_project;

use final_project; 


--creating tables -- 
create table Users (
    user_id int not null, 
    username varchar(255) not null,
    email varchar(255) not null,
    password_hash varchar(255) not null,
    user_role enum('customer', 'manager'),
    primary key(user_id)
);

create table Books (
    book_id int auto_increment, 
    title varchar(255), 
    author varchar(255),
    user_rating decimal(6,2), 
    reviews int,
    price_buy decimal(6,2),
    price_rent decimal(6,2),
    year_publ int, 
    genre varchar(255),
    primary key(book_id)
);

create table Order_Items (
    item_id int auto_increment,
    order_id int, 
    book_id int, 
    item_type enum('buy', 'rent'),
    price decimal(6,2),
    rental_returned boolean default null,
    primary key(item_id)
);

create table Orders (
    order_id int auto_increment ,
    user_id int not null,
    order_date timestamp default current_timestamp,
    payment_status enum('pending', 'paid'),
    total_price decimal(6,2), 
    email_sent boolean,  
    primary key(order_id)
);

--loading external data into books table--

bulk insert Books
from 'C:\Users\volko\OneDrive\Documentos\310_Final\/data.csv'
with (
    firstrow=2,
    fieldterminator = ',',
    rowterminator = '\n',
);