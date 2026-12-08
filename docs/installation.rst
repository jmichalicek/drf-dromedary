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