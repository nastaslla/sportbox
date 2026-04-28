class FormValidator {
    constructor(form, config) {
        this.form = form;
        this.config = config;
        this.fieldStates = {};
        this.submitButton = form.querySelector(config.submitButtonSelector);
        this.fieldHandlers = new WeakMap();

        this.init();
    }

    getFieldValue(fieldConfig, input) {
        return fieldConfig.getValue
            ? fieldConfig.getValue(input)
            : input.value;
    }

    isFieldEmpty(fieldConfig, input) {
        const value = this.getFieldValue(fieldConfig, input);
        return fieldConfig.isCheckbox
            ? !value
            : value === '';
    }

    init() {
        Object.keys(this.config.fields).forEach(fieldName => {
            const fieldConfig = this.config.fields[fieldName];
            const input = this.form.querySelector(fieldConfig.selector);
            const errorElement = this.form.querySelector(fieldConfig.errorSelector);

            this.fieldStates[fieldName] = false;

            const handleInput = () => {
                this.validateField(fieldName);
                const isEmpty = this.isFieldEmpty(fieldConfig, input);

                if (!this.fieldStates[fieldName] && !isEmpty) {
                    errorElement.classList.add('active');
                } else {
                    errorElement.classList.remove('active');
                }
                this.updateSubmitButton();
            };

            const handleBlur = () => {
                errorElement.classList.remove('active');
            };

            const handleFocus = () => {
                const isEmpty = this.isFieldEmpty(fieldConfig, input);
                if (!this.fieldStates[fieldName] && !isEmpty) {
                    errorElement.classList.add('active');
                }
            };

            this.fieldHandlers.set(input, {handleInput, handleBlur, handleFocus});

            input.addEventListener('input', handleInput);
            input.addEventListener('blur', handleBlur);
            input.addEventListener('focus', handleFocus);

            this.validateField(fieldName);
        });

        this.updateSubmitButton();

        this.form.addEventListener('submit', (e) => {
            this.validateAllFields();
            if (!this.isFormValid()) {
                e.preventDefault();
            }
        });
    }

    validateField(fieldName) {
        const fieldConfig = this.config.fields[fieldName];
        const input = this.form.querySelector(fieldConfig.selector);

        const errorElement = this.form.querySelector(fieldConfig.errorSelector);

        const value = this.getFieldValue(fieldConfig, input);
        const isEmpty = this.isFieldEmpty(fieldConfig, input);

        input.classList.remove('valid', 'invalid');

        if (isEmpty) {
            if (input.hasAttribute('required')) {
                this.fieldStates[fieldName] = false;
                return false;
            } else {
                this.fieldStates[fieldName] = true;
                return true;
            }
        }


        let allValid = true;
        const errorMessages = [];

        fieldConfig.validators.forEach(validator => {
            const result = validator(value);
            if (!result.valid) {
                allValid = false;
                if (result.message) {
                    errorMessages.push(result.message);
                }
            }
        });

        if (allValid) {
            if (fieldConfig.addValidClass) {
                input.classList.add('valid');
            }
            this.fieldStates[fieldName] = true;
        } else {
            input.classList.add('invalid');
            errorElement.textContent = this.config.errorMessageStrategy(errorMessages);
            this.fieldStates[fieldName] = false;
        }

        return allValid;
    }


    validateAllFields() {
        Object.keys(this.config.fields).forEach(this.validateField.bind(this));
    }

    updateSubmitButton() {
        if (this.submitButton) {
            this.submitButton.disabled = !this.isFormValid();
        }
    }

    isFormValid() {
        return Object.values(this.fieldStates).every(valid => valid);
    }
}

const errorStrategies = {
    firstError: (messages) => messages[0] || '',
};