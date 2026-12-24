{
    // Remember the language the visitor picks: the root page reads it first.
    for (const link of document.querySelectorAll('a[data-language]')) {
        link.addEventListener('click', () => {
            try { localStorage.setItem('site.language', link.dataset.language); } catch { /* storage blocked */ }
        });
    }
    const menu = document.querySelector('.languages');
    document.addEventListener('click', event => {
        if (!menu.contains(event.target)) menu.open = false;
    });
    menu.addEventListener('keydown', event => {
        if (event.key !== 'Escape') return;
        menu.open = false;
        menu.querySelector('summary').focus();
    });
}
