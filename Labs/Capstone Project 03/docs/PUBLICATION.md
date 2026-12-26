# Portfolio publication checklist

The public archive is rooted at `Labs/Capstone Project 03/`. Keep both the existing Capstone 02 folder and the repository-level README unchanged.

If an earlier full Capstone 03 edition was copied into the Git working directory, back up that folder outside the repository and replace it with this public-only folder rather than merging the files. Review the staged diff to ensure that no full templates, native packages, actual application code, historical evidence or private troubleshooting remain in the published path. A local .gitignore does not remove previously tracked files or Git history. If sensitive content has already been committed or pushed, assess history and credentials separately before publication.

The architecture entry point is `architecture/index.html`. It is self-contained and can be opened offline or served with GitHub Pages. GitHub's regular HTML file viewer does not run the interactive application; the link in the README assumes Pages is configured for the repository. The GIF and static images remain visible in the regular GitHub README.

All included screenshots are selected validation artifacts. Review redaction and authorization to share before publishing; none of the earlier explicitly excluded troubleshooting screenshots are included. The full engineering archive must remain outside the public repository.
