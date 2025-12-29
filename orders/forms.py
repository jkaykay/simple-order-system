from django import forms

class MultipleChoiceCheckboxWidget(forms.CheckboxSelectMultiple):
    template_name = 'widgets/multiple_checkbox.html'

class DietaryInfoField(forms.MultipleChoiceField):
    def __init__(self, *args, **kwargs):
        kwargs['widget'] = forms.CheckboxSelectMultiple  # Use Django's built-in widget
        super().__init__(*args, **kwargs)