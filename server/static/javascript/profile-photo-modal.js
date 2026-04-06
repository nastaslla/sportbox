document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('page-photo-container');
    const fileInput = document.getElementById('id_photo');
    const deleteBtn = document.getElementById('delete-photo');
    const changeBtn = document.getElementById('change-photo');
    const modal = document.getElementById('photo-modal');

    const photoUrl = container.dataset.photoUrl;
    const initials = container.dataset.initials;

    const render = (src) => {
        if (src) {
            container.innerHTML = `
            <div class="photo-container">
                <img id="user-photo" class="page-form__photo-image" src="${src}" alt="User Photo">
                <div class="photo-overlay">
                    <svg class="photo-svg" width="19" height="17" viewBox="0 0 19 17" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path fill-rule="evenodd" clip-rule="evenodd" d="M4.84091 5.25H6.15421L6.60302 4.01577L6.9137 3.16141C7.00351 2.91442 7.23825 2.75 7.50107 2.75H11.4989C11.7617 2.75 11.9965 2.91442 12.0863 3.16141L12.397 4.01577L12.8458 5.25H14.1591H14.5C15.5355 5.25 16.375 6.08947 16.375 7.125V12.75C16.375 13.7855 15.5355 14.625 14.5 14.625H4.5C3.46447 14.625 2.625 13.7855 2.625 12.75V7.125C2.625 6.08947 3.46447 5.25 4.5 5.25H4.84091ZM7.50107 0.875C6.4498 0.875 5.51085 1.53267 5.15159 2.52064L4.84091 3.375H4.5C2.42893 3.375 0.75 5.05393 0.75 7.125V12.75C0.75 14.8211 2.42893 16.5 4.5 16.5H14.5C16.5711 16.5 18.25 14.8211 18.25 12.75V7.125C18.25 5.05393 16.5711 3.375 14.5 3.375H14.1591L13.8484 2.52064C13.4892 1.53267 12.5502 0.875 11.4989 0.875H7.50107ZM11.375 9.625C11.375 10.6605 10.5355 11.5 9.5 11.5C8.46447 11.5 7.625 10.6605 7.625 9.625C7.625 8.58947 8.46447 7.75 9.5 7.75C10.5355 7.75 11.375 8.58947 11.375 9.625ZM13.25 9.625C13.25 11.6961 11.5711 13.375 9.5 13.375C7.42893 13.375 5.75 11.6961 5.75 9.625C5.75 7.55393 7.42893 5.875 9.5 5.875C11.5711 5.875 13.25 7.55393 13.25 9.625Z" fill="white"/>
                    </svg>
                </div>
            </div>`;

            container.querySelector('.photo-container').addEventListener('click', (e) => {
                if (modal.style.display === 'flex') {
                    modal.style.display = 'none';
                } else {
                    modal.style.display = 'flex';
                }
                e.stopPropagation();
            });
        } else {
            container.innerHTML = `
            <div class="photo-container">
                <div id="no-photo" class="page-form__photo-placeholder">${initials}</div>
                <div class="photo-overlay">
                    <svg class="photo-svg" width="19" height="17" viewBox="0 0 19 17" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path fill-rule="evenodd" clip-rule="evenodd" d="M4.84091 5.25H6.15421L6.60302 4.01577L6.9137 3.16141C7.00351 2.91442 7.23825 2.75 7.50107 2.75H11.4989C11.7617 2.75 11.9965 2.91442 12.0863 3.16141L12.397 4.01577L12.8458 5.25H14.1591H14.5C15.5355 5.25 16.375 6.08947 16.375 7.125V12.75C16.375 13.7855 15.5355 14.625 14.5 14.625H4.5C3.46447 14.625 2.625 13.7855 2.625 12.75V7.125C2.625 6.08947 3.46447 5.25 4.5 5.25H4.84091ZM7.50107 0.875C6.4498 0.875 5.51085 1.53267 5.15159 2.52064L4.84091 3.375H4.5C2.42893 3.375 0.75 5.05393 0.75 7.125V12.75C0.75 14.8211 2.42893 16.5 4.5 16.5H14.5C16.5711 16.5 18.25 14.8211 18.25 12.75V7.125C18.25 5.05393 16.5711 3.375 14.5 3.375H14.1591L13.8484 2.52064C13.4892 1.53267 12.5502 0.875 11.4989 0.875H7.50107ZM11.375 9.625C11.375 10.6605 10.5355 11.5 9.5 11.5C8.46447 11.5 7.625 10.6605 7.625 9.625C7.625 8.58947 8.46447 7.75 9.5 7.75C10.5355 7.75 11.375 8.58947 11.375 9.625ZM13.25 9.625C13.25 11.6961 11.5711 13.375 9.5 13.375C7.42893 13.375 5.75 11.6961 5.75 9.625C5.75 7.55393 7.42893 5.875 9.5 5.875C11.5711 5.875 13.25 7.55393 13.25 9.625Z" fill="white"/>
                    </svg>
                </div>
            </div>`;

            container.querySelector('.photo-container').addEventListener('click', (e) => {
                fileInput.click();
                e.stopPropagation();
            });
        }
    };

    render(photoUrl);

    fileInput?.addEventListener('change', e => {
        const file = e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = ev => render(ev.target.result);
        reader.readAsDataURL(file);
        modal.style.display = 'none';
    });

    deleteBtn?.addEventListener('click', () => {
        if (fileInput?.files.length) fileInput.value = '';
        else fetch('/profile/delete-photo/', {
            method: 'POST',
            headers: {'X-CSRFToken': getCookie('csrftoken')}
        }).then(res => res.json())
            .then(data => {
                if (data.status !== 'ok') alert('Ошибка');
            })
            .catch(() => alert('Ошибка'));
        render(null);
        modal.style.display = 'none';
    });

    changeBtn?.addEventListener('click', () => fileInput.click());

    document.addEventListener('click', e => {
        if (modal?.style.display === 'flex' && !modal.contains(e.target) && !container.contains(e.target))
            modal.style.display = 'none';
    });
});
