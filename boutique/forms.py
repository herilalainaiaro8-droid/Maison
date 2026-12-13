from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Message, Produit


User = get_user_model()


class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        fields = ['nom', 'description', 'prix', 'image']
        labels = {
            'nom': 'Nom de la pièce',
            'description': 'Description',
            'prix': 'Prix',
            'image': 'Photo',
        }
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'field-input',
                'placeholder': 'Ex. Vase en terre cuite',
                'autocomplete': 'off',
            }),
            'description': forms.Textarea(attrs={
                'class': 'field-input field-textarea',
                'placeholder': 'Matière, usage, détails…',
                'rows': 5,
            }),
            'prix': forms.NumberInput(attrs={
                'class': 'field-input',
                'placeholder': '85 000',
                'step': '0.01',
                'min': '0',
            }),
            'image': forms.FileInput(attrs={
                'class': 'file-input',
                'accept': 'image/jpeg,image/png',
                'data-file-input': '',
            }),
        }

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and hasattr(image, 'content_type'):
            formats_autorises = ['image/jpeg', 'image/png']
            if image.content_type not in formats_autorises:
                raise forms.ValidationError('Ce format n\'est pas accepté. Utilisez un fichier JPG ou PNG.')
            if image.size > 2 * 1024 * 1024:
                raise forms.ValidationError('Cette image est trop lourde (2 Mo maximum).')
        return image


class InscriptionForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='Adresse e-mail',
        widget=forms.EmailInput(attrs={
            'class': 'field-input',
            'placeholder': 'vous@exemple.mg',
            'autocomplete': 'email',
        }),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = "Nom d'utilisateur"
        self.fields['username'].widget.attrs.update({
            'class': 'field-input',
            'placeholder': 'Ex. hery.rakoto',
            'autocomplete': 'username',
            'autofocus': True,
        })
        for name in ('password1', 'password2'):
            self.fields[name].widget.attrs.update({
                'class': 'field-input',
                'autocomplete': 'new-password',
            })
        self.fields['password1'].label = 'Mot de passe'
        self.fields['password2'].label = 'Confirmation'


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['corps']
        widgets = {
            'corps': forms.Textarea(attrs={
                'class': 'field-input field-textarea message-input',
                'placeholder': 'Votre message…',
                'rows': 3,
                'maxlength': 2000,
                'required': True,
            }),
        }
        labels = {'corps': 'Votre message'}


class ConnexionForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = "Nom d'utilisateur"
        self.fields['username'].widget.attrs.update({
            'class': 'field-input',
            'placeholder': 'Ex. hery.rakoto',
            'autocomplete': 'username',
            'autofocus': True,
        })
        self.fields['password'].label = 'Mot de passe'
        self.fields['password'].widget.attrs.update({
            'class': 'field-input',
            'autocomplete': 'current-password',
        })
