document.addEventListener('DOMContentLoaded', () => {
    const header = document.querySelector('.site-header');

    if (header) {
        const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 8);
        onScroll();
        window.addEventListener('scroll', onScroll, { passive: true });
    }

    document.querySelectorAll('[data-dismiss]').forEach((button) => {
        button.addEventListener('click', () => {
            const alert = button.closest('.alert');
            if (!alert) return;
            alert.classList.add('is-leaving');
            setTimeout(() => alert.remove(), 260);
        });
    });

    const previewName = document.querySelector('[data-preview-nom]');
    const previewPrice = document.querySelector('[data-preview-prix]');
    const previewDesc = document.querySelector('[data-preview-desc]');
    const previewMedia = document.querySelector('[data-preview-media]');
    const nameInput = document.querySelector('#id_nom');
    const priceInput = document.querySelector('#id_prix');
    const descInput = document.querySelector('#id_description');
    const priceFormat = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 });

    const updatePreviewText = () => {
        if (previewName && nameInput) {
            previewName.textContent = nameInput.value.trim() || 'Nom de la pièce';
        }

        if (previewPrice && priceInput) {
            const value = Number(priceInput.value);
            previewPrice.textContent = Number.isFinite(value) && value > 0
                ? priceFormat.format(value)
                : '0';
        }

        if (previewDesc && descInput) {
            previewDesc.textContent = descInput.value.trim() || 'La description de la pièce apparaîtra ici.';
        }
    };

    [nameInput, priceInput, descInput].forEach((input) => {
        if (input) input.addEventListener('input', updatePreviewText);
    });

    const updatePreviewImage = (src) => {
        if (!previewMedia) return;

        let image = previewMedia.querySelector('img');
        const placeholder = previewMedia.querySelector('[data-preview-placeholder]');

        if (!image) {
            image = document.createElement('img');
            image.setAttribute('data-preview-image', '');
            image.alt = 'Aperçu de la pièce';
            if (placeholder) {
                placeholder.replaceWith(image);
            } else {
                previewMedia.prepend(image);
            }
        }

        image.src = src;
    };

    const chatThread = document.querySelector('.chat-thread');

    if (chatThread) {
        chatThread.scrollTop = chatThread.scrollHeight;
    }

    const messageInput = document.querySelector('.message-input');

    if (messageInput) {
        messageInput.addEventListener('keydown', (event) => {
            if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
                event.preventDefault();
                messageInput.form.requestSubmit();
            }
        });
    }

    document.querySelectorAll('[data-file-drop]').forEach((drop) => {
        const input = drop.querySelector('[data-file-input]');
        const preview = drop.querySelector('[data-file-preview]');
        const trigger = drop.querySelector('[data-file-trigger]');
        if (!input || !preview) return;

        const showPreview = (file) => {
            if (!file || !file.type.startsWith('image/')) return;
            const reader = new FileReader();
            reader.onload = (event) => {
                const src = event.target.result;
                preview.innerHTML = '';
                const img = document.createElement('img');
                img.src = src;
                img.alt = 'Aperçu de la nouvelle image';
                preview.appendChild(img);
                updatePreviewImage(src);
            };
            reader.readAsDataURL(file);
        };

        const openPicker = () => input.click();

        drop.addEventListener('click', (event) => {
            if (event.target === input) return;
            if (event.target.closest('[data-file-trigger]')) return;
            openPicker();
        });

        if (trigger) {
            trigger.addEventListener('click', (event) => {
                event.stopPropagation();
                openPicker();
            });
        }

        input.addEventListener('change', () => {
            showPreview(input.files[0]);
        });

        ['dragenter', 'dragover'].forEach((type) => {
            drop.addEventListener(type, (event) => {
                event.preventDefault();
                drop.classList.add('is-dragover');
            });
        });

        ['dragleave', 'drop'].forEach((type) => {
            drop.addEventListener(type, (event) => {
                event.preventDefault();
                drop.classList.remove('is-dragover');
            });
        });

        drop.addEventListener('drop', (event) => {
            const file = event.dataTransfer.files[0];
            if (!file) return;
            const transfer = new DataTransfer();
            transfer.items.add(file);
            input.files = transfer.files;
            showPreview(file);
        });
    });
});
