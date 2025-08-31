const imagemModal = document.getElementById('imagemModal');
imagemModal.addEventListener('show.bs.modal', event => {
    const img = event.relatedTarget; 
    const url = img.getAttribute('data-img-url');
    const modalImg = document.getElementById('modalImage');
    modalImg.src = url;
});