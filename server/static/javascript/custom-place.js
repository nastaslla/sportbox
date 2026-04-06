document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('.page-form');
    if (!form) return;

    const placeSelect = form.querySelector('select[name="place"]');
    const customPlaceInput = form.querySelector('input[name="custom_place"]');
    const customPlaceField = form.querySelector('.page-form__field-group.custom-place-field');

    if (!placeSelect || !customPlaceInput || !customPlaceField) return;

    const toggleCustomPlaceField = () => {
        if (placeSelect.value === 'other') {
            customPlaceField.style.display = 'flex';
        } else {
            customPlaceField.style.display = 'none';
            customPlaceInput.value = '';
        }
    };

    const syncPlaceFields = () => {
        if (customPlaceInput.value.trim()) {
            placeSelect.value = 'other';
            customPlaceField.style.display = 'flex';
        }
    };

    const initializeFields = () => {
        if (customPlaceInput.value.trim()) {
            placeSelect.value = 'other';
        }
        toggleCustomPlaceField();
    };

    placeSelect.addEventListener('change', toggleCustomPlaceField);
    customPlaceInput.addEventListener('input', syncPlaceFields);

    initializeFields();
});