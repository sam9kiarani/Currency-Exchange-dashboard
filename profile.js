//Profile picture reloader
(function () {
    function onReady(fn){ 
        if(document.readyState !== 'loading') fn();
        else document.addEventListener('DOMContentLoaded', fn);
    }

    onReady(function () {
        // Prefer our forced ID; fall back to name selector if needed.
        const input = document.getElementById('profile-picture-input') 
                || document.querySelector('input[type="file"][name$="profile_picture"]');
        const preview = document.getElementById('preview-image');

        if (!input || !preview) {
        console.warn('Profile picture input or preview img not found.');
        return;
        }

        let objectUrl = null;

        input.addEventListener('change', function () {
        const file = this.files && this.files[0];
        if (!file) {
            if (objectUrl) { URL.revokeObjectURL(objectUrl); objectUrl = null; }
            return;
        }
        if (!file.type.startsWith('image/')) {
            alert('Please select an image file.');
            this.value = '';
            return;
        }
        if (objectUrl) URL.revokeObjectURL(objectUrl);
        objectUrl = URL.createObjectURL(file);
        preview.src = objectUrl;
        preview.style.display = 'block';
        });
    });
})();



//County and Subcounty Dropdown
(function () {
    function ready(fn) {
        if (document.readyState !== 'loading') fn();
        else document.addEventListener('DOMContentLoaded', fn);
    }

    ready(function () {
        const countySelect = document.getElementById('county');
        const subcountySelect = document.getElementById('subcounty');

        if (!countySelect || !subcountySelect) {
        console.warn('County/Subcounty selects not found. Check IDs in template.');
        return;
        }

        // Disable subcounty until a county is chosen
        function disableSubcounty(disabled = true) {
        subcountySelect.disabled = disabled;
        }
        disableSubcounty(true);

        const DATA_URL = window.KENYA_COUNTIES_JSON_URL;
        if (!DATA_URL) {
        console.error('KENYA_COUNTIES_JSON_URL not set. Add the <script> with "static".');
        return;
        }

        fetch(DATA_URL, { cache: 'no-store' }) // avoid dev-cache headaches
        .then(r => {
            if (!r.ok) throw new Error('Failed to load counties.json: ' + r.status);
            return r.json();
        })
        .then(data => {
            // Populate counties (alphabetical)
            const counties = Object.keys(data).sort((a, b) => a.localeCompare(b));
            counties.forEach(name => {
            const opt = document.createElement('option');
            opt.value = name;
            opt.textContent = name;
            countySelect.appendChild(opt);
            });

            // Helper: populate subcounties for selected county
            function populateSubcounties(countyName, preselect = '') {
            subcountySelect.innerHTML = '<option value="">-- Select Subcounty --</option>';
            if (!countyName || !data[countyName]) {
                disableSubcounty(true);
                return;
            }
            const subs = [...data[countyName]].sort((a, b) => a.localeCompare(b));
            subs.forEach(s => {
                const opt = document.createElement('option');
                opt.value = s;
                opt.textContent = s;
                subcountySelect.appendChild(opt);
            });
            disableSubcounty(false);
            if (preselect && subs.includes(preselect)) {
                subcountySelect.value = preselect;
            }
            }

            // Change handler
            countySelect.addEventListener('change', function () {
            populateSubcounties(this.value, '');
            });

            // Preselect previously chosen values (after validation error, edit forms, etc.)
            const initialCounty = countySelect.dataset.initial || '';
            const initialSubcounty = subcountySelect.dataset.initial || '';
            if (initialCounty) {
            countySelect.value = initialCounty;
            populateSubcounties(initialCounty, initialSubcounty);
            }
        })
        .catch(err => {
            console.error(err);
        });
    });
})();