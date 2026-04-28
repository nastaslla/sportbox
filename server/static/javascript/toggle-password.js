document.addEventListener('DOMContentLoaded', () => {
  const config = {
    passwordWrapperClass: 'page-form__password-wrapper',
    passwordInputSelector: 'input[type="password"]',
    toggleBtnClass: 'page-form__toggle-password',
    eyeDisabledClass: 'eye-disabled',
  };

  if (typeof window.passwordToggleConfig !== 'undefined') {
    Object.assign(config, window.passwordToggleConfig);
  }

  const passwordWrappers = document.querySelectorAll(`.${config.passwordWrapperClass}`);

  passwordWrappers.forEach(passwordWrapper => {
    const passwordInput = passwordWrapper.querySelector(config.passwordInputSelector);
    const toggleBtn = passwordWrapper.querySelector(`.${config.toggleBtnClass}`);

    if (!passwordInput || !toggleBtn) return;

    const { eye, eyeSlash, eyeDisabled } = toggleBtn.dataset;

    const updateIcon = () => {
      const isEmpty = passwordInput.value.length === 0;
      const isPassword = passwordInput.type === 'password';

      toggleBtn.src = isEmpty ? eyeDisabled : (isPassword ? eye : eyeSlash);

      if (isEmpty) {
        toggleBtn.classList.add(config.eyeDisabledClass);
        toggleBtn.style.cursor = 'not-allowed';
      } else {
        toggleBtn.classList.remove(config.eyeDisabledClass);
        toggleBtn.style.cursor = 'pointer';
      }
    };

    toggleBtn.addEventListener('click', () => {
      if (passwordInput.value.length === 0) return;

      passwordInput.type = passwordInput.type === 'password' ? 'text' : 'password';
      updateIcon();
    });

    passwordInput.addEventListener('input', updateIcon);

    updateIcon();
  });
});