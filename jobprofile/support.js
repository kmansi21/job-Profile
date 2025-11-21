db.createCollection("users");
db.users.createIndex({ userid: 1 }, { unique: true })

db.createCollection("profile");
db.profiles.createIndex({ userid: 1 }, { unique: true });