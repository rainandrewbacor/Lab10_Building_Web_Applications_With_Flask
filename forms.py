from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import InputRequired, Email, Length, DataRequired

class RegisterForm(FlaskForm):
    # Add Max Length to Email Field in RegisterForm
    # Add Field Description to Email Input
    email = StringField('Email', description="Your school email address", validators=[InputRequired(), Email(), Length(max=50)])
    display_name = StringField('Display Name', description="Your display name", validators=[InputRequired(), Length(min=5, max=50)])    
    password = PasswordField('Password', validators=[InputRequired(), Length(min=4)])
    role = SelectField('Role', choices=[('user', 'User'), ('admin', 'Admin')], validators=[DataRequired()])
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    # Add Field Description to Email Input
    email = StringField('Email', description="Your school email address", validators=[InputRequired(), Email()])
    password = PasswordField('Password', validators=[InputRequired()])
    submit = SubmitField('Login')

class EditProfile(FlaskForm):
    display_name = StringField('Display Name', description="Your display name", validators=[InputRequired(), Length(min=5, max=50)])
    image_filename = FileField('Profile Picture', description="Your profile picture", validators=[FileAllowed(["jpg", "jpeg", "png"], "Please upload accepted images only (jpg/jpeg/png).")])
    submit = SubmitField('Save')
    