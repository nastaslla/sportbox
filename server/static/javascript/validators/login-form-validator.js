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
            email: {
                selector: 'input[name="login"]',
                errorSelector: '#email-error',
                validators: [
                    value => {
                        const email = value.trim();
                        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                        return re.test(email)
                            ? {valid: true}
                            : {valid: false, message: 'Введите корректный email'};
                    }
                ]
            },
            password: {
                selector: 'input[name="password"]',
                errorSelector: '#password-error',
                validators: [validatePasswordComplexity]
            },

        }
    };

    new FormValidator(form, config);
});