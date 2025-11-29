from django import forms

class AnalisisCodigoForm(forms.Form):
    codigo = forms.CharField(
        widget=forms.Textarea(attrs={
            "rows": 15,
            "placeholder": "Pega aquí tu código Java..."
        }),
        label="Código Java",
    )
