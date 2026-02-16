from app import app, db, User

with app.app_context():
    db.create_all()
    # Create an Admin
    admin = User(username='admin01', password='password123', role='admin')
    # Create a Student
    student = User(username='student01', password='password123', role='student')
    
    db.session.add(admin)
    db.session.add(student)
    db.session.commit()
    print("Default users created successfully!")