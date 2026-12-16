# Licence attribution for the vendored kombu trees

The `base/` and `head/` trees in this directory are vendored copies of
[kombu](https://github.com/celery/kombu) (the upstream repository:
https://github.com/celery/kombu), reproduced under the BSD-3-Clause
licence. The upstream licence text is reproduced below verbatim (fetched
from the upstream `LICENSE` file); the copyright notices in it are the
upstream project's.

The `head/` tree is **modified** for the blog's constructed demonstration:
`head/code/kombu/resource.py` carries a deliberately introduced regression
marked `BLOG-DEMO`. That modification is not upstream kombu, is not
endorsed by the kombu project or its contributors, and must not be read
as upstream code. Everything else in the two trees is as vendored from
upstream for the parts of 2026-11-14 and 2026-11-15; see `README.md` in
this directory for what each tree is.

---

Copyright (c) 2015-2016 Ask Solem & contributors.  All rights reserved.
Copyright (c) 2012-2014 GoPivotal Inc & contributors.  All rights reserved.
Copyright (c) 2009-2012, Ask Solem & contributors.  All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:
    * Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.
    * Redistributions in binary form must reproduce the above copyright
      notice, this list of conditions and the following disclaimer in the
      documentation and/or other materials provided with the distribution.
    * Neither the name of Ask Solem nor the
      names of its contributors may be used to endorse or promote products
      derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO,
THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL Ask Solem OR CONTRIBUTORS
BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
POSSIBILITY OF SUCH DAMAGE.
