from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm,UserChangeForm
from django.forms import fields
from django.forms.models import ModelForm
from .models import ProductReview, Profile,UserAddressBook

# Sign Up Form
class SignupForm(UserCreationForm):
    class Meta:
	    model=User
	    fields=('first_name','last_name','email','username','password1','password2')

# Review Add Form
class ReviewAdd(forms.ModelForm):
    class Meta:
	    model=ProductReview
	    fields=('review_text','review_rating')

# AddressBook Add Form
class AddressBookForm(forms.ModelForm):
	class Meta:
	    model=UserAddressBook
	    fields=('address','mobile','status')
 
# ProfileEdit
class ProfileForm(UserChangeForm):
	email = forms.EmailField(widget=forms.EmailInput(attrs={'class':'form-control'}))
	first_name = forms.CharField(max_length=100,widget=forms.TextInput(attrs={'class':'form-control'}))
	last_name = forms.CharField(max_length=100,widget=forms.TextInput(attrs={'class':'form-control'}))
	username = forms.CharField(max_length=100,widget=forms.TextInput(attrs={'class':'form-control'}))

	class Meta:
	    model=User
	    fields=('username','first_name','last_name','email','password')

# Profile Dahsboard
class CustomerForm(ModelForm):
	class Meta:
		model=Profile
		fields='__all__'
		exclude=['user']