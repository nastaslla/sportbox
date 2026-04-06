document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('.page-form');

    const validateEmail = (value) => {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!re.test(value.trim())) {
            return {valid: false, message: 'Введите корректный email'};
        }
        return {valid: true};
    };

    const validatePhone = (value) => {
        const cleaned = value.replace(/[^\d+]/g, '');

        const re = /^(\+?7|8)?[\d\- ]{10,15}$/;

        const isValid = re.test(value) && cleaned.length >= 11;

        return isValid
            ? {valid: true}
            : {valid: false, message: 'Введите корректный номер телефона'};
    };

    const validateDate = (value) => {
        if (!value) return {valid: true};
        const date = new Date(value);
        const now = new Date();
        if (date > now) {
            return {valid: false, message: 'Дата не может быть в будущем'};
        }
        return {valid: true};
    };

    const config = {
        submitButtonSelector: '.page-form__submit',
        errorMessageStrategy: errorStrategies.firstError,
        fields: {
            full_name: {
                selector: 'input[name="full_name"]',
                errorSelector: '#full-name-error',
                validators: []
            },
            email: {
                selector: 'input[name="email"]',
                errorSelector: '#email-error',
                validators: [validateEmail]
            },
            phone: {
                selector: 'input[name="phone"]',
                errorSelector: '#phone-error',
                validators: [validatePhone]
            },
            birth_date: {
                selector: 'input[name="birth_date"]',
                errorSelector: '#birth-date-error',
                validators: [validateDate]
            },
            relation: {
                selector: 'select[name="relation"]',
                errorSelector: '#relation-error',
                validators: []
            }
        }
    };

    if (form) {
        new FormValidator(form, config);
    }
});