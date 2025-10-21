create database building_material
use building_material

create table gachxay (
ma int primary key identity (1,1),
ten nvarchar(100),
gia int,
cuongdo float,
cachnhiet float,
doben float,
cacham float
)
insert into gachxay(ten,gia,cuongdo,cachnhiet,doben,cacham)
values
( N'Gạch thẻ đặc V1', 115000, 10, 0.75, 50,  45),
( N'Gạch tuy nen 2 lỗ TCVN', 75000, 8, 0.7, 50,  48),
( N'Gạch tuy nen 4 lỗ', 60000, 6, 0.65, 45, 50),
( N'Gạch tuy nen 6 lỗ A1', 108000, 5, 0.6, 40,  52),
( N'Gạch bê tông khí chưng áp (ACC)', 52000, 3.5, 0.16, 70,  60),
(N'Gạch đất nung', 120000, 10, 0.5, 50,  54),
( N'Gạch không nung', 180000, 7.5, 0.6, 60,  55),
( N'Bê tông nhẹ ALC', 300000, 4, 0.15, 75,  65),
( N'Tấm panel bê tông', 280000, 5, 0.18, 70,  60);

create table cat (
ma int primary key identity (1,1),
ten nvarchar(100),
gia int,
HamLuongBunSet float,
KhoiLuongTheTich float,
DoAm float,
MoDunDoLon float
)
INSERT INTO cat ( ten, gia, HamLuongBunSet, KhoiLuongTheTich, DoAm, MoDunDoLon)
VALUES
(N'Cát vàng (cát bê tông, cát thô)', 340000, 3, 1550, 10, 2.65),
(N'Cát đen (cát xây, cát tô)', 235000, 5, 1200, 8, 1.35),
(N'Cát san lấp', 212500, 15, 1300, 11, 1.1),
(N'Cát nhân tạo (cát nghiền, cát mịn)', 575000, 2, 1425, 5, 1.35);
