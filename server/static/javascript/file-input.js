const fileInput = document.querySelector(".file-input");
const fileWrapper = document.querySelector(".file-wrapper");
const fileLabel = fileWrapper.querySelector(".file-label");
const fileText = fileLabel.querySelector(".file-text");
const fileIcon = fileLabel.querySelector(".file-icon");

function setFileState(hasFile) {
    if (hasFile) {
        fileWrapper.classList.add("has-file");
        fileIcon.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="14" height="15" viewBox="0 0 14 15" fill="currentColor">
              <path fill-rule="evenodd" clip-rule="evenodd" d="M7.99996 2H5.99996C5.72381 2 5.49996 2.22386 5.49996 2.5V3H8.49996V2.5C8.49996 2.22386 8.2761 2 7.99996 2ZM9.99996 3V2.5C9.99996 1.39543 9.10453 0.5 7.99996 0.5H5.99996C4.89539 0.5 3.99996 1.39543 3.99996 2.5V3H3.00117H1.49987H1.25C0.835787 3 0.5 3.33579 0.5 3.75C0.5 4.16421 0.835787 4.5 1.25 4.5H1.56237L1.88007 12.1249C1.94703 13.7318 3.2692 15 4.87747 15H9.12226C10.7305 15 12.0527 13.7318 12.1197 12.1249L12.4374 4.5H12.75C13.1642 4.5 13.5 4.16421 13.5 3.75C13.5 3.33579 13.1642 3 12.75 3H12.4999H10.9986H9.99996ZM10.9361 4.5H9.99996H8.49996H5.49996H3.99996H3.06367L3.37877 12.0624C3.41225 12.8659 4.07333 13.5 4.87747 13.5H9.12226C9.9264 13.5 10.5875 12.8659 10.621 12.0624L10.9361 4.5ZM4.74976 6.5V11.5C4.74976 11.9142 5.08554 12.25 5.49976 12.25C5.91397 12.25 6.24976 11.9142 6.24976 11.5V6.5C6.24976 6.08579 5.91397 5.75 5.49976 5.75C5.08554 5.75 4.74976 6.08579 4.74976 6.5ZM8.49976 5.75C8.91397 5.75 9.24976 6.08579 9.24976 6.5V11.5C9.24976 11.9142 8.91397 12.25 8.49976 12.25C8.08554 12.25 7.74976 11.9142 7.74976 11.5V6.5C7.74976 6.08579 8.08554 5.75 8.49976 5.75Z"/>
            </svg>`;
    } else {
        fileWrapper.classList.remove("has-file");
        fileIcon.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="12" height="14" viewBox="0 0 12 14" fill="currentColor">
              <path fill-rule="evenodd" clip-rule="evenodd"
                    d="M10.5 11C10.5 11.8284 9.82843 12.5 9 12.5H3C2.17157 12.5 1.5 11.8284 1.5 11L1.5 3C1.5 2.17157 2.17157 1.5 3 1.5L5.75736 1.5C6.15518 1.5 6.53672 1.65804 6.81802 1.93934L10.0607 5.18198C10.342 5.46328 10.5 5.84482 10.5 6.24264V11ZM11.1213 4.12132C11.6839 4.68393 12 5.44699 12 6.24264L12 11C12 12.6569 10.6569 14 9 14H3C1.34315 14 0 12.6569 0 11V3C0 1.34315 1.34315 0 3 0H5.75736C6.55301 0 7.31607 0.316071 7.87868 0.87868L11.1213 4.12132ZM3.46967 8.78033C3.17678 8.48744 3.17678 8.01256 3.46967 7.71967C3.76256 7.42678 4.23744 7.42678 4.53033 7.71967L5.25 8.43934V6.25C5.25 5.83579 5.58579 5.5 6 5.5C6.41421 5.5 6.75 5.83579 6.75 6.25V8.43934L7.46967 7.71967C7.76256 7.42678 8.23744 7.42678 8.53033 7.71967C8.82322 8.01256 8.82322 8.48744 8.53033 8.78033L6.53033 10.7803C6.23744 11.0732 5.76256 11.0732 5.46967 10.7803L3.46967 8.78033Z"/>
            </svg>`;
    }
}

document.addEventListener('DOMContentLoaded', function () {
    const hasFile = fileText.textContent.trim() !== "Загрузить";
    setFileState(hasFile);
});


fileInput.addEventListener("change", () => {
    if (fileInput.files.length > 0) {
        fileText.textContent = fileInput.files[0].name;
        setFileState(true);
    } else {
        fileText.textContent = "Загрузить";
        setFileState(false);
    }
});