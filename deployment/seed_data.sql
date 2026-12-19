-- Reference food catalogue (FR-13/FR-14).
-- The app loads these rows automatically (src/models/database.py) when food_items is empty.
-- To load them manually, run this ONCE on a fresh database:
--   sqlite3 instance/health_tracker.db < deployment/schema.sql
--   sqlite3 instance/health_tracker.db < deployment/seed_data.sql
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Boiled egg',78,'1 large egg');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Cooked white rice',205,'1 cup (158 g)');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Cooked pasta',220,'1 cup (140 g)');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Whole wheat bread',80,'1 slice (28 g)');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Oatmeal, cooked',166,'1 cup (234 g)');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Grilled chicken breast',165,'100 g');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Cooked salmon',206,'100 g');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Lentil soup',230,'1 cup (240 g)');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Falafel',333,'100 g');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Plain Greek yogurt',100,'170 g container');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Whole milk',149,'1 cup (244 ml)');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Banana',105,'1 medium');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Apple',95,'1 medium');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Broccoli, cooked',55,'1 cup (156 g)');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Olive oil',119,'1 tbsp (13.5 g)');
INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES('Almonds',164,'28 g (about 23 nuts)');
