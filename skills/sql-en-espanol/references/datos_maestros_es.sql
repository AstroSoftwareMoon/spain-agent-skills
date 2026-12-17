-- Datos maestros de España para SQL (portable: PostgreSQL, MySQL 8, SQLite, SQL Server).
-- Códigos INE de comunidades autónomas y provincias + tipos de IVA vigentes.
-- Generado por spain-agent-skills. Licencia MIT.

CREATE TABLE comunidades_autonomas (
  codigo_ine CHAR(2) PRIMARY KEY,
  nombre     VARCHAR(60) NOT NULL
);

INSERT INTO comunidades_autonomas (codigo_ine, nombre) VALUES
  ('01', 'Andalucía'),
  ('02', 'Aragón'),
  ('03', 'Principado de Asturias'),
  ('04', 'Illes Balears'),
  ('05', 'Canarias'),
  ('06', 'Cantabria'),
  ('07', 'Castilla y León'),
  ('08', 'Castilla-La Mancha'),
  ('09', 'Cataluña'),
  ('10', 'Comunitat Valenciana'),
  ('11', 'Extremadura'),
  ('12', 'Galicia'),
  ('13', 'Comunidad de Madrid'),
  ('14', 'Región de Murcia'),
  ('15', 'Comunidad Foral de Navarra'),
  ('16', 'País Vasco'),
  ('17', 'La Rioja'),
  ('18', 'Ceuta'),
  ('19', 'Melilla');

CREATE TABLE provincias (
  codigo_ine   CHAR(2) PRIMARY KEY,   -- también = 2 primeros dígitos del código postal
  nombre       VARCHAR(60) NOT NULL,
  codigo_ccaa  CHAR(2) NOT NULL REFERENCES comunidades_autonomas(codigo_ine)
);

INSERT INTO provincias (codigo_ine, nombre, codigo_ccaa) VALUES
  ('01', 'Araba/Álava', '16'),
  ('02', 'Albacete', '08'),
  ('03', 'Alicante/Alacant', '10'),
  ('04', 'Almería', '01'),
  ('05', 'Ávila', '07'),
  ('06', 'Badajoz', '11'),
  ('07', 'Illes Balears', '04'),
  ('08', 'Barcelona', '09'),
  ('09', 'Burgos', '07'),
  ('10', 'Cáceres', '11'),
  ('11', 'Cádiz', '01'),
  ('12', 'Castellón/Castelló', '10'),
  ('13', 'Ciudad Real', '08'),
  ('14', 'Córdoba', '01'),
  ('15', 'A Coruña', '12'),
  ('16', 'Cuenca', '08'),
  ('17', 'Girona', '09'),
  ('18', 'Granada', '01'),
  ('19', 'Guadalajara', '08'),
  ('20', 'Gipuzkoa', '16'),
  ('21', 'Huelva', '01'),
  ('22', 'Huesca', '02'),
  ('23', 'Jaén', '01'),
  ('24', 'León', '07'),
  ('25', 'Lleida', '09'),
  ('26', 'La Rioja', '17'),
  ('27', 'Lugo', '12'),
  ('28', 'Madrid', '13'),
  ('29', 'Málaga', '01'),
  ('30', 'Murcia', '14'),
  ('31', 'Navarra', '15'),
  ('32', 'Ourense', '12'),
  ('33', 'Asturias', '03'),
  ('34', 'Palencia', '07'),
  ('35', 'Las Palmas', '05'),
  ('36', 'Pontevedra', '12'),
  ('37', 'Salamanca', '07'),
  ('38', 'Santa Cruz de Tenerife', '05'),
  ('39', 'Cantabria', '06'),
  ('40', 'Segovia', '07'),
  ('41', 'Sevilla', '01'),
  ('42', 'Soria', '07'),
  ('43', 'Tarragona', '09'),
  ('44', 'Teruel', '02'),
  ('45', 'Toledo', '08'),
  ('46', 'Valencia/València', '10'),
  ('47', 'Valladolid', '07'),
  ('48', 'Bizkaia', '16'),
  ('49', 'Zamora', '07'),
  ('50', 'Zaragoza', '02'),
  ('51', 'Ceuta', '18'),
  ('52', 'Melilla', '19');

-- Tipos de IVA (península y Baleares). Canarias: IGIC; Ceuta y Melilla: IPSI.
CREATE TABLE tipos_iva (
  codigo      VARCHAR(20) PRIMARY KEY,
  porcentaje  DECIMAL(5,2) NOT NULL,
  descripcion VARCHAR(200) NOT NULL
);

INSERT INTO tipos_iva (codigo, porcentaje, descripcion) VALUES
  ('general', 21.00, 'Tipo general'),
  ('reducido', 10.00, 'Hostelería, transporte de viajeros, vivienda nueva, algunos alimentos'),
  ('superreducido', 4.00, 'Pan, leche, frutas, verduras, libros, medicamentos'),
  ('exento', 0.00, 'Operaciones exentas (sanidad, educación, seguros, alquiler de vivienda...)');
