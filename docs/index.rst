DRF Dromedary
=============

Camel case JSON support for Django REST framework.

.. note::
   DRF Dromedary is a continuation of the work started by [@vbabiy](https://github.com/vbabiy/djangorestframework-camel-case) and other contributors

   Django REST Framework JSON CamelCase has seen very little activity
   and is not tested against recent Python, Django, or Django REST
   Framework versions although it continues to function with them.
   With that in mind the project has been forked to allow testing with
   current versions and to take advantage of language and packaging
   ecosystem improvements.


.. toctree::
  :maxdepth: 1
  :caption: Contents:

  renderers
  parsers
  utils

Installation
============

At the command line:

::

   $ pip install drf-dromedary

Add the renderer and parser to your django settings file.

.. code-block:: python

   # ...
   REST_FRAMEWORK = {
       "DEFAULT_RENDERER_CLASSES": (
           "drf_dromedary.render.CamelCaseJSONRenderer",
           "drf_dromedary.render.CamelCaseBrowsableAPIRenderer",
           # Any other renders
       ),
       "DEFAULT_PARSER_CLASSES": (
           # If you use MultiPartFormParser or FormParser, we also have a camel case version
           "drf_dromedary.parser.CamelCaseFormParser",
           "drf_dromedary.parser.CamelCaseMultiPartParser",
           "drf_dromedary.parser.CamelCaseJSONParser",
           # Any other parsers
       ),
   }
   # ...

Add the query param middleware to django settings file.

.. code-block:: python

   # ...
   MIDDLEWARE = [
       # Any other middleware
       "drf_dromedary.middleware.CamelCaseMiddleWare",
   ]
   # ...

Swapping Renderers and Parsers
==============================

By default the package uses ``rest_framework.renderers.JSONRenderer`` and ``rest_framework.parsers.JSONParser``.
You can configure a different render in the settings. CamelCaseJSONRenderer and CamelCaseJSONParser
will be subclasses of the class you specify here.

The order of operations for renderers and parsers differs and was chosen to allow for higher performance renderers and parsers to be used to convert to and from Python data structures first.

In the case of ``RENDERER_CLASS``, the data will be converted to camelcase first and then passed to the parent class' ``render()`` method.

For ``PARSER_CLASS`` the data will be parsed by the super class' ``parse()`` method first and then converted
to snake case.

In the cases

.. code-block:: python

   # ...
   JSON_CAMEL_CASE = {
       "RENDERER_CLASS": "django_orjson.rest_framework.JSONRenderer",
       "PARSER_CLASS": "django_orjson.rest_framework.JSONParser",
   }
   # ...

Underscoreize Options
=====================

**No Underscore Before Number**

As raised in ``this comment <https://github.com/krasa/StringManipulation/issues/8#issuecomment-121203018>`` there are two conventions of snake case.

.. code-block:: text

   # Case 1 (Package default)
   v2Counter -> v_2_counter
   fooBar2 -> foo_bar_2

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
