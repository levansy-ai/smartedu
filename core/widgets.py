from django import forms
from django.utils.safestring import mark_safe

class MarkdownWithMediaWidget(forms.Textarea):
    class Media:
        js = (
            "https://cdnjs.cloudflare.com/ajax/libs/markdown-it/13.0.1/markdown-it.min.js",
            "https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js",
        )
        css = {
            'all': ('admin/css/custom_admin.css',)
        }

    def __init__(self, attachments_queryset=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.attachments_queryset = attachments_queryset  # queryset MediaFile

    def render(self, name, value, attrs=None, renderer=None):
        if value is None:
            value = ""
        textarea_html = super().render(name, value, attrs, renderer)

        # HTML preview container
        preview_html = f'''
        <div id="markdown-preview-{name}" style="border:1px solid #ddd; padding:10px; margin-top:10px; background:#f9f9f9;"></div>
        <script>
        function update_preview_{name}() {{
            var mdText = document.getElementById("id_{name}").value;
            var md = window.markdownit();
            var html = md.render(mdText);

            // Chèn attachments
            var attachmentsHtml = "";
        '''
        # render attachments
        if self.attachments_queryset:
            for file in self.attachments_queryset:
                file_url = file.file.url
                title = file.title
                file_type = file.file_type
                if file_type == "image":
                    preview_html += f'attachmentsHtml += `<img src="{file_url}" alt="{title}" style="max-width:100%; margin:5px 0;">`;'
                elif file_type == "video":
                    preview_html += f'attachmentsHtml += `<video controls style="max-width:100%; margin:5px 0;"><source src="{file_url}" type="video/mp4"></video>`;'
                else:
                    preview_html += f'attachmentsHtml += `<a href="{file_url}" target="_blank">{title}</a><br>`;'

        preview_html += f'''
            document.getElementById("markdown-preview-{name}").innerHTML = html + attachmentsHtml;
            if (typeof MathJax !== "undefined") {{
                MathJax.typesetPromise();
            }}
        }}
        document.getElementById("id_{name}").addEventListener("input", update_preview_{name});
        update_preview_{name}();
        </script>
        '''
        return mark_safe(textarea_html + preview_html)
