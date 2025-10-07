from hostel_management import create_app, db
from hostel_management.models import User

app = create_app()

@app.cli.command("init-db")
def init_db_command():
    with app.app_context():
        db.create_all()
        if User.query.filter_by(role='admin').first() is None:
            admin_user = User(
                username='admin',
                email='admin@hostelhub.com',
                role='admin'
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.commit()
            print('Database initialized and admin user created.')
            print('Admin Email: admin@hostelhub.com')
            print('Admin Pass: admin123')
        else:
            print('Database already initialized.')

if __name__ == '__main__':
    app.run(debug=True)