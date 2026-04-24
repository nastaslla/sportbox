document.addEventListener('DOMContentLoaded', function () {
    const addressInput = document.getElementById('id_address');

    const addressDropdown = document.getElementById('suggestions-dropdown-address');

    let currentCityId = localStorage.getItem("currentCityId") || null;
    let vkVersion = "5.199";

    function setCurrentCityId(id) {
        currentCityId = id;
        localStorage.setItem("currentCityId", id);
    }

    function getAddressSuggestions(query) {
        if (query.length < 3) { addressDropdown.style.display = 'none'; return; }

        fetch("/search/address/", {
            method: "POST",
            headers: {"Content-Type": "application/json", "X-CSRFToken": getCookie('csrftoken')},
            body: JSON.stringify({query})
        })
        .then(res => res.json())
        .then(data => {
            const suggestions = data.suggestions || [];
            displayDropdown(addressDropdown, suggestions.map(s => s.value), (value, idx) => {
                addressInput.value = value;
                addressDropdown.style.display = "none";
                const city = suggestions[idx].data.city;
                if (city) getCityIdFromVk(city);
            });
        })
    }

    function getCityIdFromVk(cityName) {
        fetch(`/search/cities/?q=${encodeURIComponent(cityName)}&v=${vkVersion}`, {
            headers: {"X-CSRFToken": getCookie('csrftoken')}
        })
        .then(res => res.json())
        .then(data => {
            const items = data.response?.items || [];
            if (items.length > 0) {
                setCurrentCityId(items[0].id);
            }
        })
    }

    function displayDropdown(dropdown, items, onSelect) {
        if (!items.length) { dropdown.style.display = "none"; return; }
        dropdown.innerHTML = "";
        items.forEach((val, idx) => {
            const item = document.createElement("div");
            item.textContent = val;
            item.style.padding = "8px 12px";
            item.style.cursor = "pointer";
            item.style.borderBottom = "1px solid #eee";
            item.addEventListener("click", () => onSelect(val, idx));
            dropdown.appendChild(item);
        });
        dropdown.style.display = "block";
    }

    addressInput.addEventListener("input", () => getAddressSuggestions(addressInput.value));

    document.addEventListener("click", function (e) {
        if (!addressInput.contains(e.target) && !addressDropdown.contains(e.target)) addressDropdown.style.display = "none";
    });
});
