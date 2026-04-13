function sharePage() {
    const currentUrl = window.location.href;
    const title = document.title;

    if (navigator.share) {
        navigator.share({
            title: title,
            url: currentUrl
        });
    } else {
        navigator.clipboard.writeText(currentUrl);
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const qrBox = document.getElementById("qrcode-box");
    if (!qrBox) return;

    const amountInput = document.querySelector('input[name="amount"]');
    const payerInput = document.querySelector('input[name="payer_name"]');

    function isEmpty(value) {
        return !value || !value.trim();
    }

    function shouldBlur() {
        if (amountInput && isEmpty(amountInput.value)) return true;
        if (payerInput && isEmpty(payerInput.value)) return true;
        return false;
    }

    function blurQR() {
        qrBox.classList.add("qrcode-blur");
    }

    if (shouldBlur()) {
        blurQR();
    }

    if (amountInput) amountInput.addEventListener("input", blurQR);
    if (payerInput) payerInput.addEventListener("input", blurQR);
});