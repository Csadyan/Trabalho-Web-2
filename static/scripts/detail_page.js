function toggleCommentForm() {
var button = document.getElementById('toggleCommentButton');
var form = document.getElementById('commentForm');
if (form.style.display === 'none') {
    form.style.display = 'block';
    button.textContent = "Fechar Comentário"

} else {
    form.style.display = 'none';
    button.textContent = "Adicionar Comentário"

}
}

function toggleEditForm(id) {
const form = document.getElementById('edit-form-' + id);
var button = document.getElementById('toggleEditButton');
if (form.style.display === 'none') {
    form.style.display = 'block';
    button.textContent = "Fechar edição"

} else {
    form.style.display = 'none';
    button.textContent = "Editar"

}
}
