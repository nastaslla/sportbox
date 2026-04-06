document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('page-photo-container');
    const fileInput = document.getElementById('id_photo');

    const photoUrl = container.dataset.photoUrl;
    const initials = container.dataset.initials;

    const render = (src) => {
        if (src) {
            container.innerHTML = `
            <div class="photo-container">
                <img id="user-photo" class="page-form__photo-image" src="${src}" alt="User Photo">
            </div>`;
        } else {
            container.innerHTML = `
            <div class="photo-container">
                <div id="no-photo" class="page-form__photo-placeholder">${initials}</div>
            </div>`;
        }
    };

    render(photoUrl);

    fileInput?.addEventListener('change', e => {
        const file = e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = ev => render(ev.target.result);
        reader.readAsDataURL(file);
    });
});
