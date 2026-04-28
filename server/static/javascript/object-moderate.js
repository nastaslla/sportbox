document.addEventListener('DOMContentLoaded', function () {
    const closeLinks = document.querySelectorAll('.objects-list__card--return');

    closeLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();

            const url = this.getAttribute('data-moderate-url');
            if (url) {
                window.location.href = url;
            }
        });
    });
});