from marshmallow import Schema, fields, validate

class CadastroSchema(Schema):
    nome = fields.String(required=True, validate=validate.Length(min=2, max=120))
    email = fields.Email(required=True)
    senha = fields.String(required=True, validate=validate.Length(min=6))

class LoginSchema(Schema):
    email = fields.Email(required=True)
    senha = fields.String(required=True)

class ComentarioSchema(Schema):
    texto = fields.String(required=True, validate=validate.Length(min=1, max=1000))

class AvaliacaoSchema(Schema):
    nota = fields.Integer(required=True, strict=True, validate=validate.Range(min=1, max=5))
