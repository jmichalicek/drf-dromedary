Settings and Configuration
==========================

Swapping Renderers and Parsers
------------------------------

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
---------------------

No Underscore Before Number
^^^^^^^^^^^^^^^^^^^^^^^^^^^

As raised in `this comment <https://github.com/krasa/StringManipulation/issues/8#issuecomment-121203018>`_ there are two conventions of snake case.

.. code-block:: text

   # Case 1 (Package default)
   v2Counter -> v_2_counter
   fooBar2 -> foo_bar_2


Ignore Fields
^^^^^^^^^^^^^

You can also specify fields which should not have their data changed.
The specified field(s) would still have their name change, but there would be no recursion.
For example:

.. code-block:: python

   data = {"my_key": {"do_not_change": 1}}

Would become:

.. code-block:: python

   {"myKey": {"doNotChange": 1}}

However, if you set in your settings:

.. code-block:: python

   JSON_CAMEL_CASE = {
       # ...
       "JSON_UNDERSCOREIZE": {
           # ...
           "ignore_fields": ("my_key",),
           # ...
       },
       # ...
   }

The ``my_key`` field would not have its data changed:

.. code-block:: python

   {"myKey": {"do_not_change": 1}}

Ignore Keys
^^^^^^^^^^^

You can also specify keys which should *not* be renamed.
The specified field(s) would still change (even recursively).
For example:

.. code-block:: python

   data = {"unchanging_key": {"change_me": 1}}

Would become:

.. code-block:: python

   {"unchangingKey": {"changeMe": 1}}

However, if you set in your settings:

.. code-block:: python

   JSON_CAMEL_CASE = {
       # ...
       "JSON_UNDERSCOREIZE": {
           # ...
           "ignore_keys": ("unchanging_key",),
           # ...
       },
       # ...
   }

The ``unchanging_key`` field would not be renamed:

.. code-block:: python

   {"unchanging_key": {"changeMe": 1}}

ignore\_keys and ignore\_fields can be applied to the same key if required.