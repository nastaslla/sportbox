document.addEventListener('DOMContentLoaded', function() {
    const fileInput = document.querySelector('#id_statement_file');
    const form = document.querySelector('#fileUploadForm');

    fileInput.addEventListener('change', function() {
        if (this.files && this.files[0]) {
            form.submit();
        }
    });

    const dropZone = document.querySelector('.page-form__file-draganddrop');

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, highlight, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, unhighlight, false);
    });

    function highlight() {
        dropZone.style.backgroundColor = 'rgba(0, 0, 0, 0.05)';
    }

    function unhighlight() {
        dropZone.style.backgroundColor = '';
    }

    dropZone.addEventListener('drop', function(e) {
        const dt = e.dataTransfer;
        const files = dt.files;

        if (files.length > 0) {
            fileInput.files = files;
            form.submit();
        }
    });
});