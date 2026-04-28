document.getElementById('uploadForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = new FormData();
    const fileInput = document.getElementById('bookFile');
    const file = fileInput.files[0];
    
    if (!file) {
        alert('Please select a file');
        return;
    }
    
    formData.append('book', file);
    
    const progressBar = document.querySelector('#uploadProgress .progress-bar');
    const progressContainer = document.getElementById('uploadProgress');
    progressContainer.classList.remove('d-none');
    progressBar.style.width = '50%';
    
    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        progressBar.style.width = '100%';
        
        if (response.ok) {
            setTimeout(() => {
                window.location.reload();
            }, 500);
        } else {
            alert(result.error || 'Upload failed');
            progressContainer.classList.add('d-none');
        }
    } catch (error) {
        alert('Upload failed: ' + error.message);
        progressContainer.classList.add('d-none');
    }
});

document.querySelectorAll('.delete-book').forEach(button => {
    button.addEventListener('click', async function() {
        const bookId = this.dataset.bookId;
        
        if (!confirm('Are you sure you want to delete this book?')) {
            return;
        }
        
        try {
            const response = await fetch(`/delete/${bookId}`, {
                method: 'POST'
            });
            
            const result = await response.json();
            
            if (response.ok) {
                window.location.reload();
            } else {
                alert(result.error || 'Delete failed');
            }
        } catch (error) {
            alert('Delete failed: ' + error.message);
        }
    });
});
