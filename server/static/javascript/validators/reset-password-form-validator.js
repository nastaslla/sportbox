document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('.page-form');

    const config = {
        submitButtonSelector: '.page-form__submit',
        errorMessageStrategy: errorStrategies.firstError,
        fields: {
            email: {
                selector: 'input[name="email"]',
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
        }
    };

    new FormValidator(form, config);
});