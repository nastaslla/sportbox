document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('.page-form');

    const validatePasswordComplexity = (value) => {
        const errors = [];
        if (value.length < 8) errors.push('от 8 символов');
        if (!/[A-ZА-Я]/.test(value)) errors.push('минимум 1 заглавная буква');
        if (!/\d/.test(value)) errors.push('минимум 1 цифра');

        return errors.length === 0
            ? {valid: true}
            : {valid: false, message: `Пароль должен содержать: ${errors.join(', ')}`};
    };

    const config = {
        submitButtonSelector: '.page-form__submit',
        errorMessageStrategy: errorStrategies.firstError,
        fields: {
            oldpassword: {
                selector: 'input[name="oldpassword"]',
                errorSelector: '#oldpassword-error',
                validators: [validatePasswordComplexity]
            },
            password1: {
                selector: 'input[name="password1"]',
                errorSelector: '#password1-error',
                validators: [validatePasswordComplexity]
            },
            password2: {
                selector: 'input[name="password2"]',
                errorSelector: '#password2-error',
                validators: [
                    value => {
                        const password1 = form.querySelector('input[name="password1"]').value;
                        return value === password1
                            ? validatePasswordComplexity(value)
                            : {valid: false, message: 'Пароли не совпадают'};
                    }
                ]
            },
        }
    };

    const validator = new FormValidator(form, config);

    const password1Input = form.querySelector('input[name="password1"]');
    password1Input.addEventListener('input', () => {
        const password2Input = form.querySelector('input[name="password2"]');
        if (password2Input.value) validator.validateField('password2');
    });
});
