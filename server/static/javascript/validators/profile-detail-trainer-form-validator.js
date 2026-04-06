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

    const config = {
        submitButtonSelector: '.page-form__submit',
        errorMessageStrategy: errorStrategies.firstError,
        fields: {
            sport_type: {
                selector: 'select[name="sport_type"]',
                errorSelector: '#sport_type-error',
                validators: []
            },
            rank: {
                selector: 'select[name="rank"]',
                errorSelector: '#rank-error',
                validators: []
            },
            rank_date: {
                selector: 'input[name="rank_date"]',
                errorSelector: '#rank-date-error',
                validators: [validateDate]
            },
            rank_order_number: {
                selector: 'input[name="rank_order_number"]',
                errorSelector: '#rank_order_number-error',
                validators: []
            },
        }
    };

    if (form) {
        new FormValidator(form, config);
    }
});