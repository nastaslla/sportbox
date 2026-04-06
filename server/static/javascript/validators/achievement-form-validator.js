document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('.page-form');

    const validateDate = (value) => {
        if (!value) return {valid: true};
        const date = new Date(value);
        const now = new Date();
        if (date > now) {
            return {valid: false, message: 'Дата не может быть в будущем'};
        }
        return {valid: true};
    };

    const validateProtocolFile = (files) => {
        const maxBytes = 10 * 1024 * 1024;
        if (files[0].size > maxBytes) {
            return {valid: false, message: 'Размер файла не должен превышать 10 MB'};
        }
        return {valid: true};
    };

    const config = {
        submitButtonSelector: '.page-form__submit',
        errorMessageStrategy: errorStrategies.firstError,
        fields: {
            name: {
                selector: 'input[name="name"]',
                errorSelector: '#name-error',
                validators: [
                    value => {
                        if (!value.trim()) {
                            return {valid: false, message: 'Введите соревнование'};
                        }
                        return {valid: true};
                    }
                ]
            },
            date: {
                selector: 'input[name="date"]',
                errorSelector: '#date-error',
                validators: [validateDate]
            },
            place: {
                selector: 'select[name="place"]',
                errorSelector: '#place-error',
                validators: []
            },
            protocol_file: {
                selector: 'input[name="protocol_file"]',
                errorSelector: '#protocol_file-error',
                validators: [validateProtocolFile]
            }
        }
    };

    if (form) {
        new FormValidator(form, config);
    }
});