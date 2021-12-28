import mimetypes
import os
import uuid

from django.conf import settings
from django.utils.deconstruct import deconstructible


@deconstructible
class UploadTo:
    """
    This utility provides a generalised way for storing files 
    based on the dynamic folder allocated path
    """

    def __init__(self, app_name, folder_name,base_location=''):
        """
        Initialise a callable instance of the class with the given parameters
        :param app_name: the name of the app using this utility
        :param folder_name: the name of the folder where to write the file
        :param base_location: base location to provide if any
        """

        self.app_name = app_name
        self.folder_name = folder_name
        self.base_location = base_location

    def __call__(self, instance, filename):
        """
        Compute the location of where to store the file
        :param instance: the instance to which file is being uploaded
        :param filename: the original name of the file, used for the extension
        :return: the path to the uploaded image
        """

        # Path upto the file
        folder_path = str(instance.folder.get_path())
        path = os.path.join(
            self.app_name,
            folder_name,
        )
        updated_filename = self.get_file_name(path, filename)

        # Full path to the file
        destination = os.path.join(
            self.base_location,
            self.app_name,
            folder_path,
            updated_filename,
        )
        return destination

    def get_file_name(self, path, filename):
        """
        Return Updated file name in case of file already exists 
        :param path: path of folder in which the file will be stored 
        :param filename: the original name of the file
        :return: the path to the uploaded image
        """
        
        name, ext = os.path.splitext(filename)
        newpath = path+'/'+filename
        newname = filename
        counter = 0
        while os.path.exists(newpath):
            newname = name+'_' + str(counter) + ext
            newpath = path+'/'+newname
            counter = counter + 1
        return newname
