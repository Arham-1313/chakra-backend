from filemanager.models import File, Folder


def delete_title_faculty():
    """
    Script to add footer tag in the third last line of xml pages if doesn't exist
    """

    f = None

    # Get to People/Faculty folders in this XML/Departments
    for folder in Folder.objects.filter(folder_name='People'):
        folder = folder.folders.get(folder_name='Faculty')

        if 'XML' in folder.relative_path and 'Departments' in folder.relative_path:
            f = folder

        for file in File.objects.filter(folder=f):
            filepath = file.path
            f = open(filepath, 'r')
            contents = f.readlines()
            if len(contents) > 21:
                start = contents[len(contents) - 21]
                start = start.replace(' ', '')
                start = start.replace('\t', '')
                start = start.replace('\n', '')
                if start == '<FullWidthContainerbackground-color="gradient-blue">':
                    del contents[len(contents) - 21 : len(contents) - 4]
                    f = open(filepath, 'w')
                    contents = ''.join(contents)
                    f.write(contents)
                    f.close()
