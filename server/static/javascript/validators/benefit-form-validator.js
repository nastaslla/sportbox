document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('.page-form');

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
                            return {valid: false, message: 'Введите название'};
                        }
                        return {valid: true};
                    }
                ]
            },
            document_file: {
                selector: 'input[name="document_file"]',
                errorSelector: '#document_file-error',
                validators: [validateProtocolFile]
            }
        }
    };

    if (form) {
        new FormValidator(form, config);
    }
});