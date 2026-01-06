from flask import Flask, jsonify, request
from models import db, User, People, Planet, Favorite

app = Flask(__name__)


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/people', methods=['GET'])
def get_people():
    people = People.query.all()
    result = [person.serialize() for person in people]
    return jsonify({'people': result}), 200


@app.route('/people/<int:people_id>', methods=['GET'])
def get_person(people_id):
    person = People.query.get(people_id)

    if not person:
        return {'message': 'Invalid request'}, 404
    
    result = {'person': person.serialize()}
    return jsonify(result), 200


@app.route('/planets', methods=['GET'])
def get_planets():
    planets = Planet.query.all()
    result = [planet.serialize() for planet in planets]
    return jsonify({'planets': result}), 200


@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_planet(planet_id):
    planet = Planet.query.get(planet_id)

    if not planet:
        return {'message': 'Invalid request'}, 404
    
    result = {'planet': planet.serialize()}
    return jsonify(result), 200


@app.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()
    result = [user.serialize() for user in users]
    return jsonify({'users': result}), 200

@app.route('/users', methods=['POST'])
def add_new_user():
    data = request.get_json()

    required_flied = ['username', 'password', 'full_name', 'email']
    for file in required_flied:
        if file not in file:
            return {'message': f'Missing data: {file}'}, 400
        
    if User.query.filter_by(user_name=data['user_name']).first():
        return {'message': 'user name already exist'}, 400
    
    if User.query.filter_by(email=data['email']).first():
        return {'message': 'email already exist'}, 400
    
    new_user = User(
        user_name= data['user_name'],
        password= data['password'],
        full_name=data['full_name'],
        email=data['email']
    )

    db.session.add(new_user)
    db.session.commit()
    result = {'message': 'user created', 'user': new_user.serialize()}
    return jsonify(result), 201


@app.route('/users/<int:user_id>/favorites', methods=['GET'])
def get_user_favorites(user_id):
    favorites = Favorite.query.filter_by(user_id=user_id).all()
    result = [favorite.serialize() for favorite in favorites]
    return jsonify({'favorites': result}), 200


@app.route('/users/<int:user_id>/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(user_id, planet_id):
    planet = Planet.query.get(planet_id)

    if not planet:
        return {'message': 'Planet not found'}, 404

    existing_favorite_planet = Favorite.query.filter_by(user_id=user_id, planet_id = planet_id).first()

    if existing_favorite_planet:
        return {'message': 'This planet is alredy saved as favorite'}, 400
    
    new_favorite_planet = Favorite(user_id=user_id, planet_id = planet_id)

    db.session.add(new_favorite_planet)
    db.session.commit()

    return {'message': 'Planet saved as favorite'}, 201


@app.route('/users/<int:user_id>/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(user_id, people_id):
    person = People.query.get(people_id)

    if not person:
        return {'message': 'Person not found'}, 404
    
    existing_favorite_person = Favorite.query.filter_by(user_id=user_id, people_id = people_id).first()

    if existing_favorite_person:
        return {'message': 'This person is alaredy saved as favorite'}, 400

    new_favorite_person = Favorite(user_id=user_id, people_id = people_id)

    db.session.add(new_favorite_person)
    db.session.commit()

    return {'message': 'Person saved as favorite'}, 201

@app.route('/users/<int:user_id>/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(user_id, planet_id):

    existing_favorite_planet = Favorite.query.filter_by(user_id=user_id, planet_id = planet_id).first()

    if not existing_favorite_planet:
        return {'message': 'This planet is not saved as favorite'}, 404
    
    db.session.delete(existing_favorite_planet)
    db.session.commit()

    return {'message': 'Planet removed as favorite'}, 200


@app.route('/users/<int:user_id>/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(user_id, people_id):

    existing_favorite_person = Favorite.query.filter_by(user_id=user_id, people_id = people_id).first()

    if not existing_favorite_person:
        return {'message': 'This person is not saved as favorite'}, 404
    
    db.session.delete(existing_favorite_person)
    db.session.commit()

    return {'message': 'Person removed as favorite'}, 200


if __name__ == '__main__':
    app.run(debug=True)