import os
from flask import Flask,jsonify
from flask_cors import CORS
from .config import Config
from .extensions import db,migrate,jwt,api

def create_app(test_config=None):
 app=Flask(__name__);app.config.from_object(Config)
 if test_config: app.config.update(test_config)
 db.init_app(app);migrate.init_app(app,db);jwt.init_app(app);api.init_app(app)
 CORS(app,origins=[os.getenv('FRONTEND_URL','http://localhost:3000')],supports_credentials=True)
 from . import models
 from .routes.api import bp
 api.register_blueprint(bp)
 @app.get('/health')
 def health():return jsonify(status='ok')
 @app.errorhandler(404)
 def not_found(_):return jsonify(erro='Rota não encontrada.'),404
 @app.cli.command('seed')
 def seed_command():
  from .seed import carregar_seed
  carregar_seed();print('Dados de exemplo carregados.')
 return app
