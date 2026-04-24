document.addEventListener('DOMContentLoaded', function () {
    const sportInput = document.getElementById('id_sport_school');
    const sportDropdown = document.getElementById('suggestions-dropdown-sport_school');

    let currentCityId = localStorage.getItem("currentCityId") || null;
    let vkVersion = "5.199";

    function getSportSchoolsSuggestions(query) {
        if (!currentCityId || query.length < 3) { sportDropdown.style.display = 'none'; return; }

        fetch(`/search/schools/?q=${encodeURIComponent(query)}&city_id=${currentCityId}&v=${vkVersion}`, {
            headers: {"X-CSRFToken": getCookie('csrftoken')}
        })
        .then(res => res.json())
        .then(data => {
            const schools = data.response?.items || [];
            displayDropdown(sportDropdown, schools.map(s => s.title), (value) => {
                sportInput.value = value;
                sportDropdown.style.display = "none";
            });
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

    sportInput.addEventListener("input", () => getSportSchoolsSuggestions(sportInput.value));

    document.addEventListener("click", function (e) {
        if (!sportInput.contains(e.target) && !sportDropdown.contains(e.target)) sportDropdown.style.display = "none";
    });
});
