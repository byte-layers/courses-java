INSERT INTO contact_group (name) VALUES ('Famille'), ('Travail');

INSERT INTO contact (lastname, firstname, email, tel, group_id) VALUES
  ('Martin', 'Léa', 'lea.martin@example.org', '0601020304', 1),
  ('Durand', 'Karim', 'karim.durand@acme.test', '0611223344', 2),
  ('Petit', 'Sophie', 'sophie.petit@acme.test', NULL, 2);

INSERT INTO address (street, city, zip_code, contact_id) VALUES
  ('12 rue des Lilas', 'Toulouse', '31000', 1),
  ('3 allée Jean Jaurès', 'Toulouse', '31000', 2),
  ('8 quai de la Fosse', 'Nantes', '44000', 2);
