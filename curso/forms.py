from django import forms

MAIN_DEFAULT = """public class Main {
    public static void main(String[] args) {
        System.out.println("");
    }
}
"""

class AnalisisCodigoForm(forms.Form):
    codigo = forms.CharField(
        widget=forms.Textarea(attrs={
            "rows": 15,
            "style": "resize: both; width: 100%; min-width: 300px;"
        }),
        label="Código Java",
        initial=MAIN_DEFAULT
    )
