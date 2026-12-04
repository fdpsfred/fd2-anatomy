#ifndef FD2_H
#define FD2_H

/* Umbrella header: includes the shared header and every subsystem header.
 *
 * The sources must compile as C++ (WPP386). Everything the subsystem headers
 * declare has C linkage, so under the C++ compiler public symbols keep their
 * plain C names in the object files and the linker map. A definition whose
 * type contains a pointer to function (a function-pointer table) must itself
 * sit between FD2_EXTERN_C_BEGIN and FD2_EXTERN_C_END: "pointer to C-linkage
 * function" is a different type from "pointer to C++-linkage function". */

#ifdef __cplusplus
#define FD2_EXTERN_C_BEGIN extern "C" {
#define FD2_EXTERN_C_END   }
#else
#define FD2_EXTERN_C_BEGIN
#define FD2_EXTERN_C_END
#endif

FD2_EXTERN_C_BEGIN

#include "common.h"
#include "ail.h"
#include "anim.h"
#include "audio.h"
#include "battle.h"
#include "crt.h"
#include "dialog.h"
#include "field.h"
#include "gfx.h"
#include "input.h"
#include "life.h"
#include "rsrc.h"
#include "save.h"
#include "spell.h"
#include "table.h"
#include "ui_menu.h"
#include "util.h"

FD2_EXTERN_C_END

#endif /* FD2_H */
