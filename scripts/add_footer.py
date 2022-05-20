from tabnanny import check
from filemanager.models import File,Folder

def add_footer():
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
            footer = '\t\t<Footer></Footer>\n'
            footer1 = '<Footer></Footer>'
            footer2 = '<Footer/>'
            check = contents[len(contents)-3].replace(" ","")
            check = check.replace("\t","")
            check = check.replace("\n","")
            print(check)
            if check!=footer1 and check!=footer2:
                contents.insert(len(contents)-2,footer)
                f = open(filepath,'w')
                contents="".join(contents)
                f.write(contents)
                f.close()
