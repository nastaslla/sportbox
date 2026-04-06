document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('.page-form');

    const validatePhone = (value) => {
        const cleaned = value.replace(/[^\d+]/g, '');

        const re = /^(\+?7|8)?[\d\- ]{10,15}$/;

        const isValid = re.test(value) && cleaned.length >= 11;

        return isValid
            ? {valid: true}
            : {valid: false, message: 'Введите корректный номер телефона'};
    };

    const validateDate = (value) => {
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
            requiredMessage: 'Введите ФИО',
            validators: []
        },
        email: {
            selector: 'input[name="email"]',
            errorSelector: '#email-error',
            requiredMessage: 'Введите email',
            validators: [
                value => {
                    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                    return re.test(value)
                        ? {valid: true}
                        : {valid: false, message: 'Введите корректный email'};
                }
            ]
        },
        phone: {
            selector: 'input[name="phone"]',
            errorSelector: '#phone-error',
            requiredMessage: 'Введите номер телефона',
            validators: [validatePhone]
        },
        birth_date: {
            selector: 'input[name="birth_date"]',
            errorSelector: '#birth-date-error',
            requiredMessage: 'Укажите дату рождения',
            validators: [validateDate]
        },
        address: {
            selector: 'input[name="address"]',
            errorSelector: '#address-error',
            validators: [
                value => {
                    if (!value.trim()) {
                        return {valid: false, message: 'Введите адрес проживания'};
                    }
                    return {valid: true};
                }
            ]
        },
        educational_institution: {
            selector: 'input[name="educational_institution"]',
            errorSelector: '#educational_institution-error',
            validators: [
                value => {
                    if (!value.trim()) {
                        return {valid: false, message: 'Введите место учебы'};
                    }
                    return {valid: true};
                }
            ]
        },
    }
};


    if (form) {
        new FormValidator(form, config);
    }
});